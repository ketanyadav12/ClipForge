"""Stage 1: Download YouTube video or validate uploaded file."""
import logging
import os
from pathlib import Path

logger = logging.getLogger(__name__)


def ingest(
    project_id: str,
    source_type: str,
    source_url: str | None,
    source_file_path: str | None,
) -> str:
    storage_path = os.getenv("LOCAL_STORAGE_PATH", "./data/uploads")
    project_dir = Path(storage_path) / project_id
    project_dir.mkdir(parents=True, exist_ok=True)

    if source_type == "youtube":
        if not source_url:
            raise ValueError("YouTube URL is required")
        return _download_youtube(source_url, project_dir)
    elif source_type == "upload":
        if not source_file_path or not Path(source_file_path).exists():
            raise FileNotFoundError(f"Uploaded file not found: {source_file_path}")
        return source_file_path
    else:
        raise ValueError(f"Unknown source_type: {source_type}")


def _download_youtube(url: str, project_dir: Path) -> str:
    import yt_dlp

    output_template = str(project_dir / "source.%(ext)s")
    ydl_opts = {
        "format": "bestvideo[ext=mp4][height<=1080]+bestaudio[ext=m4a]/best[ext=mp4]/best",
        "outtmpl": output_template,
        "quiet": True,
        "no_warnings": True,
        "merge_output_format": "mp4",
        "postprocessors": [{
            "key": "FFmpegVideoConvertor",
            "preferedformat": "mp4",
        }],
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        ext = info.get("ext", "mp4")

    # Find downloaded file
    candidates = list(project_dir.glob("source.*"))
    if not candidates:
        raise FileNotFoundError("yt-dlp downloaded nothing — check URL and permissions")

    # Prefer .mp4
    mp4 = project_dir / "source.mp4"
    if mp4.exists():
        return str(mp4)
    return str(candidates[0])
