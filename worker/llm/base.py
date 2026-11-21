"""Abstract base class for LLM clip-selection adapters."""
from abc import ABC, abstractmethod


class BaseLLMAdapter(ABC):

    @abstractmethod
    def select_clips(
        self,
        transcript_text: str,
        words: list[dict],
        duration: float,
        clip_length: str,
    ) -> list[dict]:
        """
        Send transcript to LLM and get structured clip candidates back.

        Returns list of:
        {
            "start": float,
            "end": float,
            "hook_title": str,
            "virality_score": int,  # 0-100
            "reason": str,
            "mood": str,
            "key_moments": [{"time": float, "type": str}]
        }
        """
        ...
