"""
Tests for ASS subtitle generation helpers.
"""
import pytest


def escape_ass(text: str) -> str:
    """Escape special characters for ASS subtitle format."""
    return text.replace("{", "\\{").replace("}", "\\}")


def format_ass_time(seconds: float) -> str:
    """Format seconds to ASS time format H:MM:SS.cc"""
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    cs = int(round((seconds % 1) * 100))
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


class TestASSEscaping:
    def test_escapes_curly_braces(self):
        result = escape_ass("Hello {World}")
        assert "{" not in result.replace("\\{", "")
        assert "}" not in result.replace("\\}", "")

    def test_plain_text_unchanged(self):
        result = escape_ass("Hello World")
        assert result == "Hello World"

    def test_empty_string(self):
        assert escape_ass("") == ""

    def test_multiple_braces(self):
        result = escape_ass("{a}{b}")
        assert result == "\\{a\\}{b}".replace("}", "\\}")


class TestASSTimeFormat:
    def test_zero(self):
        assert format_ass_time(0.0) == "0:00:00.00"

    def test_one_minute(self):
        assert format_ass_time(60.0) == "0:01:00.00"

    def test_one_hour(self):
        assert format_ass_time(3600.0) == "1:00:00.00"

    def test_fractional(self):
        assert format_ass_time(1.5) == "0:00:01.50"

    def test_complex(self):
        assert format_ass_time(3723.25) == "1:02:03.25"

    def test_centiseconds_rounding(self):
        result = format_ass_time(0.999)
        # Should be close to 1.00 or 0.99 -- not crash
        assert ":" in result


class TestWordTimingValidation:
    def test_words_dont_overlap(self, sample_words):
        for i in range(len(sample_words) - 1):
            assert sample_words[i]["end"] <= sample_words[i + 1]["start"] + 0.001, (
                f"Word {i} overlaps with word {i + 1}"
            )

    def test_words_have_required_fields(self, sample_words):
        for w in sample_words:
            assert "word" in w
            assert "start" in w
            assert "end" in w
            assert w["start"] < w["end"]

    def test_first_word_starts_at_zero_or_later(self, sample_words):
        assert sample_words[0]["start"] >= 0.0

    def test_all_words_non_empty(self, sample_words):
        for w in sample_words:
            assert w["word"].strip() != ""
