"""Scene cut detection using PySceneDetect."""
import logging

logger = logging.getLogger(__name__)


def detect_scenes(video_path: str) -> list[dict]:
    """
    Returns list of {time: float, type: 'cut'|'fade'}.
    Phase 1 will implement PySceneDetect.
    """
    raise NotImplementedError("Scene detection -- Phase 1")
