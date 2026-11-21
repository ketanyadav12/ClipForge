"""Stage 3: Select best clips using LLM + audio + scene scoring."""
import logging

logger = logging.getLogger(__name__)


def select_clips(project_id: str, transcript: dict, video_path: str, clip_length: str) -> list[dict]:
    """Phase 1 will implement multi-signal clip scoring."""
    raise NotImplementedError("Select stage -- Phase 1")
