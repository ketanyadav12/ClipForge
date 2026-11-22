"""Stage 5: Generate ASS subtitles and burn them in with FFmpeg."""
import logging
import os
import subprocess
from pathlib import Path

logger = logging.getLogger(__name__)


def caption(
    project_id: str,
    clip_data: dict,
    reframed_path: str,
    preset_id: str,
) -> str:
    start = clip_data["start"]
    end = clip_data["end"]
    idx = clip_data.get("index", 0)
    all_words = clip_data.get("words", [])

    storage_path = os.getenv("LOCAL_STORAGE_PATH", "./data/uploads")
    tmp_dir = Path(storage_path) / project_id / "tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    out_dir = Path(storage_path) / project_id / "clips"
    out_dir.mkdir(parents=True, exist_ok=True)

    # Filter words to this clip and shift timestamps to clip-relative time
    clip_words = [
        {**w, "start": round(w["start"] - start, 3), "end": round(w["end"] - start, 3)}
        for w in all_words
        if start <= w["start"] <= end and w.get("word", "").strip()
    ]

    ass_path = str(tmp_dir / f"subs_{idx:03d}.ass")
    output_path = str(out_dir / f"captioned_{idx:03d}.mp4")

    from worker.subtitles.ass_generator import generate_ass
    generate_ass(clip_words, preset_id, ass_path)

    # Build FFmpeg subtitle filter
    # On Linux: ass=path  On Windows: escape colons
    safe_ass = ass_path.replace("\\", "/")
    if ":" in safe_ass and os.name != "nt":
        safe_ass = safe_ass.replace(":", "\\:")

    cmd = [
        "ffmpeg", "-y",
        "-i", reframed_path,
        "-vf", f"ass={safe_ass}",
        "-c:v", "libx264", "-preset", "fast", "-crf", "22",
        "-c:a", "copy",
        output_path,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    if result.returncode != 0:
        logger.warning(f"Caption burn-in failed, using reframed without captions: {result.stderr[-400:]}")
        return reframed_path  # graceful fallback
    return output_path
