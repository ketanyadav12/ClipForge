"""Stage 3: Select best clips using LLM + audio + scene scoring."""
import logging
import os

logger = logging.getLogger(__name__)


def get_target_range(clip_length: str) -> tuple[float, float, float]:
    """Returns (target, min, max) in seconds."""
    defaults = {
        "30": (30, 25, 35),
        "40": (40, 35, 45),
        "60": (60, 50, 65),
        "auto": (40, 20, 65),
    }
    return defaults.get(clip_length, (40, 20, 65))


def snap_to_word_boundaries(
    start: float, end: float, words: list[dict], tolerance: float = 3.0
) -> tuple[float, float]:
    snapped_start = start
    snapped_end = end
    for w in words:
        if abs(w["start"] - start) <= tolerance:
            snapped_start = w["start"]
            break
    for w in reversed(words):
        if abs(w["end"] - end) <= tolerance:
            snapped_end = w["end"]
            break
    return snapped_start, snapped_end


def remove_overlaps(clips: list[dict]) -> list[dict]:
    sorted_clips = sorted(clips, key=lambda c: c.get("final_score", 0), reverse=True)
    result: list[dict] = []
    for clip in sorted_clips:
        overlaps = any(
            not (clip["end"] <= kept["start"] or clip["start"] >= kept["end"])
            for kept in result
        )
        if not overlaps:
            result.append(clip)
    return sorted(result, key=lambda c: c["start"])


def calc_audio_score(start: float, end: float, peaks: list[dict]) -> float:
    if not peaks:
        return 50.0
    in_range = [p["energy"] for p in peaks if start <= p["time"] <= end]
    if not in_range:
        return 30.0
    return min(100.0, (sum(in_range) / len(in_range)) * 100)


def calc_scene_score(start: float, end: float, scenes: list[dict]) -> float:
    if not scenes:
        return 50.0
    cuts_in = sum(1 for s in scenes if start <= s["time"] <= end)
    duration = max(1, end - start)
    density = cuts_in / duration  # cuts per second
    return min(100.0, density * 200)  # normalize


def select_clips(
    project_id: str,
    transcript: dict,
    video_path: str,
    clip_length: str,
) -> list[dict]:
    words = transcript["words"]
    full_text = transcript["full_text"]
    duration = transcript.get("duration", 0)
    target, min_dur, max_dur = get_target_range(clip_length)

    # --- LLM selection ---
    from worker.llm.factory import get_llm_adapter
    adapter = get_llm_adapter()
    try:
        llm_clips = adapter.select_clips(full_text, words, duration, clip_length)
        logger.info(f"[{project_id}] LLM returned {len(llm_clips)} clips")
    except Exception as e:
        logger.error(f"[{project_id}] LLM failed: {e}")
        llm_clips = _fallback_clips(words, duration, min_dur, max_dur)

    # --- Audio energy (best effort) ---
    energy_peaks: list[dict] = []
    try:
        from worker.audio.analysis import analyze_audio_energy
        energy_peaks = analyze_audio_energy(video_path)
    except Exception as e:
        logger.warning(f"[{project_id}] Audio analysis skipped: {e}")

    # --- Scene detection (best effort) ---
    scenes: list[dict] = []
    try:
        from worker.scene.detect import detect_scenes
        scenes = detect_scenes(video_path)
    except Exception as e:
        logger.warning(f"[{project_id}] Scene detection skipped: {e}")

    # --- Score + validate ---
    scored: list[dict] = []
    for clip in llm_clips:
        try:
            start = float(clip.get("start", 0))
            end = float(clip.get("end", 0))
        except (TypeError, ValueError):
            continue

        # Clamp to video bounds
        start = max(0.0, min(start, duration - 5))
        end = max(start + 5, min(end, duration))

        # Snap to word boundaries
        start, end = snap_to_word_boundaries(start, end, words)

        actual_dur = end - start
        if actual_dur < 10:
            continue  # too short

        # Enforce length constraint
        if actual_dur > max_dur + 5:
            end = start + max_dur

        llm_score = float(clip.get("virality_score", 50))
        audio_score = calc_audio_score(start, end, energy_peaks)
        scene_score = calc_scene_score(start, end, scenes)
        word_count = sum(1 for w in words if start <= w["start"] <= end)
        wps = word_count / max(1, end - start)
        speech_score = min(100.0, wps * 15)

        final_score = (
            0.50 * llm_score +
            0.25 * audio_score +
            0.15 * scene_score +
            0.10 * speech_score
        )

        scored.append({**clip, "start": start, "end": end, "final_score": final_score})

    # Remove overlaps, keep highest-scored
    deduped = remove_overlaps(scored)

    # Cap at max clips
    max_clips = int(os.getenv("MAX_CLIPS_PER_PROJECT", "10"))
    return deduped[:max_clips]


def _fallback_clips(
    words: list[dict], duration: float, min_dur: float, max_dur: float
) -> list[dict]:
    """Simple fallback: split video into evenly-spaced segments."""
    if duration < min_dur or not words:
        return []

    clips = []
    target = (min_dur + max_dur) / 2
    num = max(1, int(duration // target))
    step = duration / num

    for i in range(min(num, 5)):
        start = i * step
        end = min(start + target, duration)
        clips.append({
            "start": start,
            "end": end,
            "hook_title": f"Clip {i + 1}",
            "virality_score": 50,
            "reason": "Fallback clip (LLM unavailable)",
            "mood": "energetic",
            "key_moments": [],
        })
    return clips
