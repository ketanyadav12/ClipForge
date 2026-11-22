"""Stage 7: Final encode to 1080x1920 MP4 + thumbnail."""
import logging
import os
import subprocess
from pathlib import Path

logger = logging.getLogger(__name__)


def export(project_id: str, clip_data: dict, captioned_path: str) -> dict:
    idx = clip_data.get("index", 0)
    storage_path = os.getenv("LOCAL_STORAGE_PATH", "./data/uploads")
    out_dir = Path(storage_path) / project_id / "clips"
    out_dir.mkdir(parents=True, exist_ok=True)

    output_path = str(out_dir / f"clip_{idx:03d}.mp4")
    thumbnail_path = str(out_dir / f"thumb_{idx:03d}.jpg")

    # Final H.264/AAC encode with faststart for web streaming
    cmd = [
        "ffmpeg", "-y",
        "-i", captioned_path,
        "-c:v", "libx264", "-preset", "fast", "-crf", "23",
        "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart",
        "-pix_fmt", "yuv420p",
        output_path,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    if result.returncode != 0:
        raise RuntimeError(f"FFmpeg export failed:\n{result.stderr[-800:]}")

    # Thumbnail at 1-second mark
    thumb_cmd = [
        "ffmpeg", "-y",
        "-i", output_path,
        "-ss", "00:00:01",
        "-vframes", "1",
        "-q:v", "2",
        thumbnail_path,
    ]
    subprocess.run(thumb_cmd, capture_output=True, timeout=30)

    return {
        "output_path": output_path,
        "thumbnail_path": thumbnail_path if Path(thumbnail_path).exists() else None,
    }
