"""Stage 1: Download YouTube video or validate uploaded file."""
import logging

logger = logging.getLogger(__name__)


def ingest(project_id: str, source_type: str, source_url: str | None, source_file_path: str | None) -> dict:
    """Phase 1 will implement yt-dlp download and file validation."""
    raise NotImplementedError("Ingest stage -- Phase 1")
