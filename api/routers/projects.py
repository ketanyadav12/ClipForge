import uuid
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional, AsyncGenerator

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from fastapi.responses import FileResponse, StreamingResponse
from sqlalchemy.orm import Session
from sse_starlette.sse import EventSourceResponse
from redis import Redis
import redis.asyncio as aioredis

from api.config import settings
from api.db.session import get_db
from api.dependencies import get_current_user
from api.models.user import User
from api.models.project import Project
from api.models.job import Job
from api.models.clip import Clip
from api.schemas.project import ProjectResponse, ProjectListItem
from api.schemas.clip import ClipResponse
from api.services.storage.filesystem import FileSystemStorage

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/projects", tags=["projects"])

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def get_storage() -> FileSystemStorage:
    return FileSystemStorage(settings.local_storage_path)


def clip_to_dict(clip: Clip) -> dict:
    return {
        "id": clip.id,
        "project_id": clip.project_id,
        "start_time": clip.start_time,
        "end_time": clip.end_time,
        "duration": round(clip.end_time - clip.start_time, 1),
        "hook_title": clip.hook_title,
        "virality_score": clip.virality_score,
        "mood": clip.mood,
        "caption_preset_id": clip.caption_preset_id,
        "music_volume": clip.music_volume,
        "status": clip.status,
        "download_url": f"/clips/{clip.id}/download" if clip.output_path else None,
        "thumbnail_url": f"/clips/{clip.id}/thumbnail" if clip.thumbnail_path else None,
        "created_at": clip.created_at.isoformat(),
    }


def enqueue_pipeline(project_id: str, options: dict) -> str:
    """Enqueue the pipeline in RQ using a string function path."""
    conn = Redis.from_url(settings.redis_url)
    from rq import Queue
    q = Queue("clipforge", connection=conn)
    job = q.enqueue(
        "worker.pipeline.orchestrator.run_pipeline",
        project_id,
        options,
        job_timeout=7200,
        result_ttl=86400,
    )
    conn.close()
    return job.id


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@router.post("", status_code=status.HTTP_201_CREATED)
async def create_project(
    source_type: str = Form(...),
    clip_length: str = Form("auto"),
    rights_acknowledged: str = Form("false"),
    source_url: Optional[str] = Form(None),
    file: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Rights check (required legal gate)
    if rights_acknowledged.lower() not in ("true", "1", "yes"):
        raise HTTPException(
            status_code=403,
            detail="You must acknowledge that you own this content or have permission to repurpose it.",
        )

    # Validate inputs
    if source_type == "youtube":
        if not source_url:
            raise HTTPException(400, "YouTube URL is required")
        if not any(x in source_url for x in ["youtube.com", "youtu.be"]):
            raise HTTPException(400, "Invalid YouTube URL")
    elif source_type == "upload":
        if not file:
            raise HTTPException(400, "File upload is required")
    else:
        raise HTTPException(400, f"Invalid source_type: {source_type}")

    if clip_length not in ("30", "40", "60", "auto"):
        raise HTTPException(400, "clip_length must be 30, 40, 60, or auto")

    # Save uploaded file (before creating DB record)
    source_file_path: Optional[str] = None
    storage = get_storage()
    project_id = str(uuid.uuid4())

    if file:
        content = await file.read()
        max_bytes = settings.max_upload_size_mb * 1024 * 1024
        if len(content) > max_bytes:
            raise HTTPException(413, f"File too large (max {settings.max_upload_size_mb} MB)")
        ext = Path(file.filename or "video.mp4").suffix or ".mp4"
        source_file_path = storage.save_bytes(project_id, f"source{ext}", content)

    # Create DB records
    project = Project(
        id=project_id,
        user_id=current_user.id,
        source_type=source_type,
        source_url=source_url,
        source_file_path=source_file_path,
        clip_length=clip_length,
        status="pending",
    )
    db.add(project)

    job_record = Job(
        project_id=project_id,
        stage="ingest",
        progress=0,
        started_at=datetime.utcnow(),
    )
    db.add(job_record)
    db.commit()
    db.refresh(project)

    # Enqueue pipeline
    try:
        rq_id = enqueue_pipeline(project_id, {
            "source_type": source_type,
            "source_url": source_url,
            "source_file_path": source_file_path,
            "clip_length": clip_length,
        })
        job_record.rq_job_id = rq_id
        db.commit()
    except Exception as e:
        logger.error(f"Failed to enqueue job: {e}")
        project.status = "error"
        job_record.error_message = str(e)
        db.commit()

    return {
        "id": project_id,
        "status": project.status,
        "source_type": source_type,
        "clip_length": clip_length,
        "created_at": project.created_at.isoformat(),
    }


@router.get("")
def list_projects(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    projects = (
        db.query(Project)
        .filter(Project.user_id == current_user.id)
        .order_by(Project.created_at.desc())
        .limit(50)
        .all()
    )
    return [
        {
            "id": p.id,
            "source_type": p.source_type,
            "source_url": p.source_url,
            "clip_length": p.clip_length,
            "status": p.status,
            "duration_seconds": p.duration_seconds,
            "created_at": p.created_at.isoformat(),
        }
        for p in projects
    ]


@router.get("/{project_id}")
def get_project(
    project_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == current_user.id,
    ).first()
    if not project:
        raise HTTPException(404, "Project not found")

    job = db.query(Job).filter(Job.project_id == project_id).first()
    clips = db.query(Clip).filter(Clip.project_id == project_id).all()

    return {
        "id": project.id,
        "source_type": project.source_type,
        "source_url": project.source_url,
        "clip_length": project.clip_length,
        "status": project.status,
        "duration_seconds": project.duration_seconds,
        "created_at": project.created_at.isoformat(),
        "job": {
            "stage": job.stage if job else None,
            "progress": job.progress if job else 0,
            "error": job.error_message if job else None,
        } if job else None,
        "clips": [clip_to_dict(c) for c in clips],
    }


@router.get("/{project_id}/events")
async def project_events(
    project_id: str,
    db: Session = Depends(get_db),
):
    """Server-Sent Events stream for real-time pipeline progress."""

    async def event_generator() -> AsyncGenerator[dict, None]:
        # Send current DB state immediately
        project = db.query(Project).filter(Project.id == project_id).first()
        job = db.query(Job).filter(Job.project_id == project_id).first() if project else None

        if project and project.status in ("done", "error"):
            clips = db.query(Clip).filter(Clip.project_id == project_id).all()
            yield {
                "data": json.dumps({
                    "stage": "done" if project.status == "done" else "error",
                    "progress": 100 if project.status == "done" else 0,
                    "message": "Clips ready!" if project.status == "done" else "Processing failed",
                    "clip_count": len(clips),
                    "done": project.status == "done",
                    "error": job.error_message if job and project.status == "error" else None,
                })
            }
            return

        # Subscribe to Redis pub/sub
        r = aioredis.Redis.from_url(settings.redis_url)
        pubsub = r.pubsub()
        await pubsub.subscribe(f"project:{project_id}:events")

        try:
            async for message in pubsub.listen():
                if message["type"] == "message":
                    data = json.loads(message["data"])
                    yield {"data": json.dumps(data)}
                    if data.get("done") or data.get("error"):
                        break
        finally:
            await pubsub.unsubscribe(f"project:{project_id}:events")
            await r.aclose()

    return EventSourceResponse(event_generator())


@router.get("/{project_id}/clips")
def get_clips(
    project_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == current_user.id,
    ).first()
    if not project:
        raise HTTPException(404, "Project not found")

    clips = db.query(Clip).filter(Clip.project_id == project_id).all()
    return [clip_to_dict(c) for c in clips]


@router.delete("/{project_id}", status_code=204)
def delete_project(
    project_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == current_user.id,
    ).first()
    if not project:
        raise HTTPException(404, "Project not found")

    # Soft delete: just mark as deleted (file cleanup in Phase 4)
    db.delete(project)
    db.commit()
