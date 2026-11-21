"""Claude (Anthropic) LLM adapter for clip selection."""
import logging
from worker.llm.base import BaseLLMAdapter

logger = logging.getLogger(__name__)


class ClaudeAdapter(BaseLLMAdapter):

    def __init__(self, api_key: str, model: str = "claude-3-5-haiku-latest"):
        self.api_key = api_key
        self.model = model

    def select_clips(
        self,
        transcript_text: str,
        words: list[dict],
        duration: float,
        clip_length: str,
    ) -> list[dict]:
        """Phase 1 will implement Anthropic API call."""
        raise NotImplementedError("ClaudeAdapter -- Phase 1")
