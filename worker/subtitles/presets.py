"""Caption preset definitions -- 5 TikTok-style ASS presets."""

PRESETS: dict[str, dict] = {
    "tiktok_bold": {
        "name": "TikTok Bold",
        "font": "Anton",
        "font_size": 72,
        "primary_color": "&H00FFFFFF",   # white
        "outline_color": "&H00000000",   # black
        "outline_size": 4,
        "shadow": 1,
        "position": "bottom",
        "highlight_color": "&H0000FFFF",  # yellow
        "animation": "word_highlight",
    },
    "minimal_white": {
        "name": "Minimal White",
        "font": "Inter",
        "font_size": 60,
        "primary_color": "&H00FFFFFF",
        "outline_color": "&H00000000",
        "outline_size": 0,
        "shadow": 0,
        "position": "center",
        "highlight_color": "&H00FFFFFF",
        "animation": "fade_in",
    },
    "neon_glow": {
        "name": "Neon Glow",
        "font": "Orbitron",
        "font_size": 64,
        "primary_color": "&H00FFFF00",   # cyan
        "outline_color": "&H0000FFFF",   # yellow glow
        "outline_size": 3,
        "shadow": 2,
        "position": "center",
        "highlight_color": "&H000080FF",  # orange
        "animation": "word_pulse",
    },
    "cinematic": {
        "name": "Cinematic",
        "font": "Playfair Display",
        "font_size": 56,
        "primary_color": "&H00E8D5B7",   # cream
        "outline_color": "&H00000000",
        "outline_size": 1,
        "shadow": 0,
        "position": "top",
        "highlight_color": "&H004FAFFF",  # gold
        "animation": "letter_space",
    },
    "hype": {
        "name": "Hype",
        "font": "Montserrat",
        "font_size": 76,
        "primary_color": "&H000055FF",   # orange
        "outline_color": "&H00000000",
        "outline_size": 5,
        "shadow": 2,
        "position": "bottom",
        "highlight_color": "&H000000FF",  # red
        "animation": "word_bounce",
    },
}


def get_preset(preset_id: str) -> dict:
    return PRESETS.get(preset_id, PRESETS["tiktok_bold"])
