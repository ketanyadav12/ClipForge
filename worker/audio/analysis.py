"""Audio energy analysis for clip scoring."""
import logging
import os
import subprocess
import tempfile
from pathlib import Path

logger = logging.getLogger(__name__)

try:
    import librosa
    import numpy as np
    LIBROSA_AVAILABLE = True
except ImportError:
    LIBROSA_AVAILABLE = False
    logger.info("librosa not available — audio energy scoring skipped")


def analyze_audio_energy(video_path: str) -> list[dict]:
    """
    Returns list of {time: float, energy: float (0-1)} for the whole video.
    Uses librosa if available, otherwise returns empty list.
    """
    if not LIBROSA_AVAILABLE:
        return []

    # Extract mono audio to a temp wav file
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        wav_path = tmp.name

    try:
        cmd = [
            "ffmpeg", "-y", "-i", video_path,
            "-ac", "1", "-ar", "16000",
            "-vn", wav_path,
        ]
        subprocess.run(cmd, capture_output=True, timeout=120, check=True)

        y, sr = librosa.load(wav_path, sr=16000)
        # RMS energy in 1-second frames
        frame_len = sr  # 1 second
        hop_len = sr // 2  # 0.5 second hop

        rms = librosa.feature.rms(y=y, frame_length=frame_len, hop_length=hop_len)[0]
        rms_norm = rms / (rms.max() + 1e-8)

        peaks = []
        for i, energy in enumerate(rms_norm):
            time = i * (hop_len / sr)
            peaks.append({"time": round(time, 2), "energy": round(float(energy), 4)})

        return peaks
    except Exception as e:
        logger.warning(f"Audio energy analysis failed: {e}")
        return []
    finally:
        try:
            os.unlink(wav_path)
        except Exception:
            pass
