"""Audio energy analysis for clip scoring."""
import logging

logger = logging.getLogger(__name__)


def analyze_audio_energy(video_path: str) -> list[dict]:
    """
    Returns list of {time: float, energy: float} peaks.
    Phase 1 will implement pydub/librosa analysis.
    """
    raise NotImplementedError("Audio analysis -- Phase 1")
