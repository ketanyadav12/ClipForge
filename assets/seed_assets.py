#!/usr/bin/env python3
"""
ClipForge -- Seed placeholder music and SFX using FFmpeg.

Usage:
    python assets/seed_assets.py

Requirements:
    - FFmpeg on PATH

Generates short synthesized audio files so the pipeline works out of the box
without real music assets. Replace these with properly licensed tracks from
Pixabay, Mixkit, Freesound (CC0), or similar sources.
"""

import subprocess
import sys
from pathlib import Path

ASSETS_DIR = Path(__file__).parent
MUSIC_DIR = ASSETS_DIR / "music"
SFX_DIR = ASSETS_DIR / "sfx"

MUSIC_DIR.mkdir(exist_ok=True)
SFX_DIR.mkdir(exist_ok=True)


def ffmpeg(*args: str, output: str) -> bool:
    """Run FFmpeg, skip if output already exists."""
    if Path(output).exists():
        print(f"  [skip] {output} already exists")
        return True
    cmd = ["ffmpeg", "-y", *args, output]
    print(f"  [gen]  {output}")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"  [ERR]  {result.stderr[-400:]}", file=sys.stderr)
        return False
    return True


def check_ffmpeg():
    try:
        subprocess.run(["ffmpeg", "-version"], capture_output=True, check=True)
    except (FileNotFoundError, subprocess.CalledProcessError):
        print("ERROR: FFmpeg not found on PATH. Install FFmpeg first.", file=sys.stderr)
        sys.exit(1)


def seed_music():
    print("\nGenerating placeholder music tracks...")

    # Energetic -- fast chord (440 + 660 + 880 Hz)
    ffmpeg(
        "-f", "lavfi",
        "-i", "aevalsrc=sin(2*PI*440*t)+sin(2*PI*660*t)+sin(2*PI*880*t):s=44100:d=60",
        "-af", "volume=0.3,afade=t=in:st=0:d=1,afade=t=out:st=58:d=2",
        "-c:a", "libmp3lame", "-b:a", "128k",
        output=str(MUSIC_DIR / "energetic_placeholder_01.mp3"),
    )

    # Calm -- low drone (220 + 330 Hz)
    ffmpeg(
        "-f", "lavfi",
        "-i", "aevalsrc=sin(2*PI*220*t)*0.5+sin(2*PI*330*t)*0.3:s=44100:d=60",
        "-af", "volume=0.25,afade=t=in:st=0:d=3,afade=t=out:st=57:d=3",
        "-c:a", "libmp3lame", "-b:a", "128k",
        output=str(MUSIC_DIR / "calm_placeholder_01.mp3"),
    )

    # Happy -- major triad (C5 + E5 + G5)
    ffmpeg(
        "-f", "lavfi",
        "-i", "aevalsrc=sin(2*PI*523*t)+sin(2*PI*659*t)*0.7+sin(2*PI*784*t)*0.5:s=44100:d=60",
        "-af", "volume=0.3,afade=t=in:st=0:d=1,afade=t=out:st=58:d=2",
        "-c:a", "libmp3lame", "-b:a", "128k",
        output=str(MUSIC_DIR / "happy_placeholder_01.mp3"),
    )

    # Dramatic -- low rumble (55 + 110 Hz)
    ffmpeg(
        "-f", "lavfi",
        "-i", "aevalsrc=sin(2*PI*55*t)*0.8+sin(2*PI*110*t)*0.4:s=44100:d=60",
        "-af", "volume=0.35,afade=t=in:st=0:d=5,afade=t=out:st=55:d=5",
        "-c:a", "libmp3lame", "-b:a", "128k",
        output=str(MUSIC_DIR / "dramatic_placeholder_01.mp3"),
    )


def seed_sfx():
    print("\nGenerating placeholder SFX...")

    # Whoosh -- frequency sweep
    ffmpeg(
        "-f", "lavfi",
        "-i", "aevalsrc=sin(2*PI*(200+1800*t/0.4)*t):s=44100:d=0.4",
        "-af", "volume=0.6,afade=t=out:st=0.2:d=0.2",
        "-c:a", "libmp3lame", "-b:a", "128k",
        output=str(SFX_DIR / "whoosh.mp3"),
    )

    # Pop -- short sine burst with decay
    ffmpeg(
        "-f", "lavfi",
        "-i", "aevalsrc=sin(2*PI*800*t)*exp(-t*20):s=44100:d=0.3",
        "-af", "volume=0.8",
        "-c:a", "libmp3lame", "-b:a", "128k",
        output=str(SFX_DIR / "pop.mp3"),
    )

    # Impact -- pink noise burst
    ffmpeg(
        "-f", "lavfi",
        "-i", "anoisesrc=d=0.5:color=pink:a=0.5",
        "-af", "volume=0.7,afade=t=out:st=0.1:d=0.4",
        "-c:a", "libmp3lame", "-b:a", "128k",
        output=str(SFX_DIR / "impact.mp3"),
    )

    # Chime -- bell tone (C6 + E6)
    ffmpeg(
        "-f", "lavfi",
        "-i", "aevalsrc=sin(2*PI*1047*t)*exp(-t*5)+sin(2*PI*1319*t)*0.5*exp(-t*6):s=44100:d=1.0",
        "-af", "volume=0.6",
        "-c:a", "libmp3lame", "-b:a", "128k",
        output=str(SFX_DIR / "chime.mp3"),
    )

    # Click -- very short tick
    ffmpeg(
        "-f", "lavfi",
        "-i", "aevalsrc=sin(2*PI*2000*t)*exp(-t*100):s=44100:d=0.1",
        "-af", "volume=0.9",
        "-c:a", "libmp3lame", "-b:a", "128k",
        output=str(SFX_DIR / "click.mp3"),
    )

    # Success -- ascending arpeggio
    ffmpeg(
        "-f", "lavfi",
        "-i", "aevalsrc=sin(2*PI*523*t)*if(lt(t,0.15),1,0)+sin(2*PI*659*t)*if(between(t,0.15,0.3),1,0)+sin(2*PI*784*t)*if(gt(t,0.3),1,0):s=44100:d=0.6",
        "-af", "volume=0.6,afade=t=out:st=0.4:d=0.2",
        "-c:a", "libmp3lame", "-b:a", "128k",
        output=str(SFX_DIR / "success.mp3"),
    )


if __name__ == "__main__":
    check_ffmpeg()
    seed_music()
    seed_sfx()
    print("\nPlaceholder assets generated!")
    print(f"   Music: {MUSIC_DIR}")
    print(f"   SFX:   {SFX_DIR}")
    print("\nReplace these files with real CC0-licensed tracks from:")
    print("  - https://pixabay.com/music/")
    print("  - https://mixkit.co/free-stock-music/")
    print("  - https://freesound.org/ (filter: CC0)")
