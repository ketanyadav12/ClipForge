import pytest
import os
import sys

# Ensure api/ and worker/ are importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


@pytest.fixture
def sample_words():
    """A minimal word-timestamp list for testing."""
    return [
        {"word": "The", "start": 0.0, "end": 0.3, "confidence": 0.99},
        {"word": "secret", "start": 0.4, "end": 0.8, "confidence": 0.98},
        {"word": "nobody", "start": 0.9, "end": 1.3, "confidence": 0.97},
        {"word": "tells", "start": 1.4, "end": 1.7, "confidence": 0.99},
        {"word": "you", "start": 1.8, "end": 2.0, "confidence": 0.99},
    ]


@pytest.fixture
def sample_llm_clips():
    """Mock LLM clip output for testing."""
    return [
        {
            "start": 10.0,
            "end": 40.0,
            "hook_title": "The secret nobody tells you",
            "virality_score": 85,
            "reason": "Strong hook + punchline",
            "mood": "energetic",
            "key_moments": [
                {"time": 12.0, "type": "emphasis"},
                {"time": 38.0, "type": "punchline"},
            ],
        },
        {
            "start": 120.0,
            "end": 160.0,
            "hook_title": "This one trick changed everything",
            "virality_score": 72,
            "reason": "Good engagement arc",
            "mood": "happy",
            "key_moments": [{"time": 145.0, "type": "reveal"}],
        },
    ]
