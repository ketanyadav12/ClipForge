"""
Tests for clip selection logic.
These pure-Python helpers are tested here; Phase 1 adds integration tests.
"""
import pytest


def score_clip(
    llm_score: float,
    audio_energy: float,
    scene_density: float,
    speech_density: float,
) -> float:
    """Weighted scoring formula from the architecture plan."""
    return (
        0.50 * llm_score
        + 0.25 * audio_energy
        + 0.15 * scene_density
        + 0.10 * speech_density
    )


def snap_to_sentence(
    start: float,
    end: float,
    words: list[dict],
    tolerance: float = 3.0,
) -> tuple[float, float]:
    """Snap clip boundaries to nearest word boundaries."""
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
    """Remove overlapping clips, keeping higher-scored ones."""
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


class TestScoringFormula:
    def test_pure_llm_score(self):
        score = score_clip(80, 0, 0, 0)
        assert score == pytest.approx(40.0)

    def test_all_signals_equal(self):
        score = score_clip(100, 100, 100, 100)
        assert score == pytest.approx(100.0)

    def test_weights_sum_to_one(self):
        assert 0.50 + 0.25 + 0.15 + 0.10 == pytest.approx(1.0)

    def test_llm_dominates(self):
        high_llm = score_clip(90, 20, 20, 20)
        low_llm = score_clip(20, 90, 90, 90)
        assert high_llm > low_llm

    def test_zero_score(self):
        assert score_clip(0, 0, 0, 0) == pytest.approx(0.0)


class TestSentenceBoundarySnapping:
    def test_snaps_start_to_word(self, sample_words):
        snapped_start, _ = snap_to_sentence(0.1, 2.5, sample_words)
        assert snapped_start == pytest.approx(0.0, abs=0.01)

    def test_snaps_end_to_word(self, sample_words):
        _, snapped_end = snap_to_sentence(0.0, 1.9, sample_words)
        assert snapped_end == pytest.approx(2.0, abs=0.01)

    def test_no_mid_word_cut(self, sample_words):
        start, _ = snap_to_sentence(0.2, 1.5, sample_words)
        assert start <= 0.4

    def test_exact_boundary_unchanged(self, sample_words):
        start, end = snap_to_sentence(0.0, 2.0, sample_words)
        assert start == pytest.approx(0.0)
        assert end == pytest.approx(2.0)


class TestOverlapRemoval:
    def test_removes_overlap(self):
        clips = [
            {"start": 0, "end": 40, "final_score": 80},
            {"start": 30, "end": 70, "final_score": 60},  # overlaps first
            {"start": 80, "end": 120, "final_score": 75},
        ]
        result = remove_overlaps(clips)
        assert len(result) == 2
        for i in range(len(result) - 1):
            assert result[i]["end"] <= result[i + 1]["start"]

    def test_keeps_higher_score_on_overlap(self):
        clips = [
            {"start": 0, "end": 40, "final_score": 80},
            {"start": 20, "end": 60, "final_score": 95},  # higher score
        ]
        result = remove_overlaps(clips)
        assert len(result) == 1
        assert result[0]["final_score"] == 95

    def test_no_overlap_keeps_all(self):
        clips = [
            {"start": 0, "end": 30, "final_score": 70},
            {"start": 60, "end": 90, "final_score": 65},
            {"start": 120, "end": 150, "final_score": 80},
        ]
        result = remove_overlaps(clips)
        assert len(result) == 3

    def test_adjacent_clips_not_overlapping(self):
        clips = [
            {"start": 0, "end": 30, "final_score": 70},
            {"start": 30, "end": 60, "final_score": 65},  # touching, not overlapping
        ]
        result = remove_overlaps(clips)
        assert len(result) == 2
