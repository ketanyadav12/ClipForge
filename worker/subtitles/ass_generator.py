"""Generate ASS (SubStation Alpha) subtitle files for FFmpeg burn-in."""
import logging

logger = logging.getLogger(__name__)


def generate_ass(words: list[dict], preset_id: str, output_path: str) -> str:
    """
    Generate an ASS file with word-by-word karaoke highlighting.
    Phase 1 will implement full ASS generation.
    Returns path to generated .ass file.
    """
    raise NotImplementedError("ASS generator -- Phase 1")
