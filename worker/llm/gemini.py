"""Gemini LLM adapter for clip selection."""
import logging
from worker.llm.base import BaseLLMAdapter

logger = logging.getLogger(__name__)


class GeminiAdapter(BaseLLMAdapter):

    def __init__(self, api_key: str, model: str = "gemini-1.5-flash"):
        self.api_key = api_key
        self.model = model

    def select_clips(
        self,
        transcript_text: str,
        words: list[dict],
        duration: float,
        clip_length: str,
    ) -> list[dict]:
        """Phase 1 will implement Gemini API call."""
        raise NotImplementedError("GeminiAdapter -- Phase 1")
