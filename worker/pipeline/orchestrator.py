"""
ClipForge full pipeline orchestrator.
Entry point called by RQ: worker.pipeline.orchestrator.run_pipeline
"""
import json
import logging
import os
import subprocess
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)


def run_pipeline(project_id: str, options: dict) -> None:
    """Main RQ job. Runs all 7 stages and publishes SSE events via Redis."""
    import redis as redis_lib
    from api.db.session import SessionLocal
    from api.models.project import Project
    from api.models.job import Job
    from api.models.clip import Clip
    from api.models.transcript import Transcript

    redis_conn = redis_lib.Redis.from_url(os.getenv("REDIS_URL", "redis://redis:6379/0"))
    db = SessionLocal()

    def publish(stage: str, progress: int, message: str,
                clip_count=None, done=False, error=None):
        payload = json.dumps({
            "stage": stage, "progress": progress, "message": message,
            "clip_count": clip_count, "done": done, "error": error,
        })
        try:
            redis_conn.publish(f"project:{project_id}:events", payload)
        except Exception as e:
            logger.warning(f"Redis publish failed: {e}")

        # Update DB job
        try:
            job = db.query(Job).filter(Job.project_id == project_id).first()
            if job:
                job.stage = stage
                job.progress = progress
                if error:
                    job.error_message = str(error)[:1000]
                if done or error:
                    job.finished_at = datetime.utcnow()
                db.commit()
        except Exception as e:
            logger.warning(f"DB job update failed: {e}")

    try:
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project:
            raise RuntimeError(f"Project {project_id} not found in DB")
        project.status = "processing"
        db.commit()

        # ------------------------------------------------------------------ #
        # Stage 1 — INGEST
        # ------------------------------------------------------------------ #
        publish("ingest", 5, "Downloading video...")
        from worker.pipeline.ingest import ingest
        video_path = ingest(
            project_id,
            options.get("source_type", "youtube"),
            options.get("source_url"),
            options.get("source_file_path"),
        )
        logger.info(f"[{project_id}] Video ready at {video_path}")

        # Probe duration
        try:
            r = subprocess.run(
                ["ffprobe", "-v", "error", "-show_entries", "format=duration",
                 "-of", "default=noprint_wrappers=1:nokey=1", video_path],
                capture_output=True, text=True, timeout=30,
            )
            duration = float(r.stdout.strip())
            project.duration_seconds = int(duration)
            db.commit()
        except Exception as e:
            logger.warning(f"Duration probe failed: {e}")
            duration = 0.0

        max_dur = int(os.getenv("MAX_VIDEO_DURATION_SECONDS", "3600"))
        if duration > max_dur:
            raise RuntimeError(f"Video too long ({int(duration)}s, max {max_dur}s)")

        publish("ingest", 15, f"Video ready ({int(duration)}s)")

        # ------------------------------------------------------------------ #
        # Stage 2 — TRANSCRIBE
        # ------------------------------------------------------------------ #
        publish("transcribe", 20, "Transcribing audio... (this may take a few minutes)")
        from worker.pipeline.transcribe import transcribe
        transcript = transcribe(project_id, video_path)
        logger.info(f"[{project_id}] Transcript: {len(transcript['words'])} words")

        # Persist transcript
        existing = db.query(Transcript).filter(Transcript.project_id == project_id).first()
        if existing:
            existing.words_json = json.dumps(transcript["words"])
            existing.full_text = transcript["full_text"]
        else:
            db.add(Transcript(
                project_id=project_id,
                words_json=json.dumps(transcript["words"]),
                full_text=transcript["full_text"],
            ))
        db.commit()
        publish("transcribe", 40, f"Transcribed {len(transcript['words'])} words")

        # ------------------------------------------------------------------ #
        # Stage 3 — SELECT
        # ------------------------------------------------------------------ #
        publish("select", 42, "AI is finding the best moments...")
        from worker.pipeline.select import select_clips
        clips = select_clips(
            project_id, transcript, video_path, options.get("clip_length", "auto")
        )

        if not clips:
            raise RuntimeError(
                "No clips selected. The video may be too short or have no clear speech segments."
            )

        publish("select", 50, f"Found {len(clips)} great moments", clip_count=len(clips))

        # Create Clip DB records
        clip_records: list[Clip] = []
        for i, c in enumerate(clips):
            rec = Clip(
                project_id=project_id,
                start_time=c["start"],
                end_time=c["end"],
                hook_title=c.get("hook_title"),
                virality_score=c.get("virality_score", 0),
                mood=c.get("mood"),
                key_moments_json=json.dumps(c.get("key_moments", [])),
                caption_preset_id="tiktok_bold",
                status="rendering",
            )
            db.add(rec)
            clip_records.append(rec)
        db.commit()
        for rec in clip_records:
            db.refresh(rec)

        # ------------------------------------------------------------------ #
        # Stages 4-7 — PER-CLIP: reframe, caption, export
        # ------------------------------------------------------------------ #
        all_words = transcript.get("words", [])
        from worker.pipeline.reframe import reframe
        from worker.pipeline.caption import caption
        from worker.pipeline.export import export

        for i, (raw_clip, db_clip) in enumerate(zip(clips, clip_records)):
            clip_data = {
                **raw_clip,
                "index": i,
                "words": all_words,
                "db_id": db_clip.id,
            }
            base_pct = 50 + int((i / len(clips)) * 45)

            publish("reframe", base_pct + 1,
                    f"Reframing clip {i + 1}/{len(clips)} to vertical 9:16...")
            reframed = reframe(project_id, clip_data, video_path)

            publish("caption", base_pct + 5,
                    f"Adding animated captions to clip {i + 1}...")
            captioned = caption(project_id, clip_data, reframed, db_clip.caption_preset_id)

            publish("export", base_pct + 10,
                    f"Exporting clip {i + 1}...")
            result = export(project_id, clip_data, captioned)

            db_clip.output_path = result["output_path"]
            db_clip.thumbnail_path = result["thumbnail_path"]
            db_clip.status = "done"
            db.commit()

        # ------------------------------------------------------------------ #
        # Done
        # ------------------------------------------------------------------ #
        project.status = "done"
        db.commit()
        publish("done", 100, "All clips ready!", clip_count=len(clips), done=True)
        logger.info(f"[{project_id}] Pipeline complete — {len(clips)} clips")

    except Exception as exc:
        logger.exception(f"[{project_id}] Pipeline failed")
        try:
            project = db.query(Project).filter(Project.id == project_id).first()
            if project:
                project.status = "error"
                db.commit()
        except Exception:
            pass
        publish("error", 0, f"Processing failed: {exc}", error=str(exc), done=True)

    finally:
        db.close()
        redis_conn.close()
