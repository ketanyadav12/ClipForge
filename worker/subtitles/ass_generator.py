"""
ASS (SubStation Alpha) subtitle file generator.
Produces word-by-word TikTok-style karaoke highlighting.
"""
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def format_ass_time(seconds: float) -> str:
    """Convert seconds to ASS time format: H:MM:SS.cc"""
    s = max(0.0, seconds)
    h = int(s // 3600)
    m = int((s % 3600) // 60)
    sec = int(s % 60)
    cs = int(round((s % 1) * 100))
    if cs >= 100:
        cs = 99
    return f"{h}:{m:02d}:{sec:02d}.{cs:02d}"


def escape_ass_text(text: str) -> str:
    """Escape characters that have meaning in ASS."""
    return (
        text
        .replace("\\", "\\\\")
        .replace("{", "\\{")
        .replace("}", "\\}")
        .replace("\n", "\\N")
    )


def group_words_into_lines(
    words: list[dict], max_words: int = 4, max_chars: int = 32
) -> list[list[dict]]:
    """Group words into short subtitle lines."""
    lines: list[list[dict]] = []
    current: list[dict] = []
    current_chars = 0

    for w in words:
        word_len = len(w.get("word", ""))
        if current and (len(current) >= max_words or current_chars + word_len + 1 > max_chars):
            lines.append(current)
            current = []
            current_chars = 0
        current.append(w)
        current_chars += word_len + 1

    if current:
        lines.append(current)
    return lines


def generate_ass(words: list[dict], preset_id: str, output_path: str) -> str:
    """
    Generate an ASS file with word-by-word karaoke highlighting.
    Returns the path to the written file.
    """
    from worker.subtitles.presets import get_preset
    p = get_preset(preset_id)

    font = p.get("font", "Anton")
    font_size = p.get("font_size", 72)
    primary = p.get("primary_color", "&H00FFFFFF")
    highlight = p.get("highlight_color", "&H0000FFFF")
    outline_color = p.get("outline_color", "&H00000000")
    outline_size = p.get("outline_size", 4)
    shadow = p.get("shadow", 1)

    alignment_map = {"bottom": 2, "top": 8, "center": 5}
    alignment = alignment_map.get(p.get("position", "bottom"), 2)
    margin_v = 120 if p.get("position") == "bottom" else 80

    header = (
        "[Script Info]\n"
        "ScriptType: v4.00+\n"
        "PlayResX: 1080\n"
        "PlayResY: 1920\n"
        "ScaledBorderAndShadow: yes\n"
        "\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, "
        "OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, "
        "ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding\n"
        f"Style: Default,{font},{font_size},{primary},{highlight},"
        f"{outline_color},&H00000000,1,0,0,0,100,100,0,0,1,"
        f"{outline_size},{shadow},{alignment},60,60,{margin_v},1\n"
        "\n"
        "[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )

    if not words:
        Path(output_path).write_text(header, encoding="utf-8")
        return output_path

    lines = group_words_into_lines(words, max_words=4)
    events: list[str] = []

    for line in lines:
        if not line:
            continue
        line_start = line[0]["start"]
        line_end = line[-1]["end"] + 0.05  # small overlap

        parts: list[str] = []
        for w in line:
            dur_cs = max(1, int(round((w["end"] - w["start"]) * 100)))
            word_text = escape_ass_text(w.get("word", ""))
            # \k = karaoke fill duration in centiseconds
            # \kf = karaoke fill (animated)
            parts.append(f"{{\\kf{dur_cs}}}{word_text} ")

        text = "".join(parts).rstrip()
        t_start = format_ass_time(line_start)
        t_end = format_ass_time(line_end)
        events.append(
            f"Dialogue: 0,{t_start},{t_end},Default,,0,0,0,,{text}"
        )

    content = header + "\n".join(events) + "\n"
    Path(output_path).write_text(content, encoding="utf-8")
    logger.info(f"Generated ASS with {len(events)} lines -> {output_path}")
    return output_path
