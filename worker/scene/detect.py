"""Scene cut detection using PySceneDetect."""
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

try:
    from scenedetect import open_video, SceneManager, ContentDetector
    SCENEDETECT_AVAILABLE = True
except ImportError:
    SCENEDETECT_AVAILABLE = False
    logger.info("PySceneDetect not available — scene scoring skipped")


def detect_scenes(video_path: str) -> list[dict]:
    """
    Returns list of {time: float, type: 'cut'}.
    Uses PySceneDetect if available.
    """
    if not SCENEDETECT_AVAILABLE:
        return []
    try:
        video = open_video(video_path)
        manager = SceneManager()
        manager.add_detector(ContentDetector(threshold=27.0))
        manager.detect_scenes(video, show_progress=False)
        scene_list = manager.get_scene_list()
        cuts = []
        for scene in scene_list:
            t = scene[0].get_seconds()
            cuts.append({"time": round(t, 3), "type": "cut"})
        return cuts
    except Exception as e:
        logger.warning(f"Scene detection failed: {e}")
        return []
