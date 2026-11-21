"""LLM adapter factory -- reads LLM_PROVIDER env var."""
import os
from worker.llm.base import BaseLLMAdapter


def get_llm_adapter() -> BaseLLMAdapter:
    provider = os.getenv("LLM_PROVIDER", "gemini").lower()
    if provider == "gemini":
        from worker.llm.gemini import GeminiAdapter
        return GeminiAdapter(api_key=os.getenv("GEMINI_API_KEY", ""))
    elif provider == "claude":
        from worker.llm.claude import ClaudeAdapter
        return ClaudeAdapter(api_key=os.getenv("ANTHROPIC_API_KEY", ""))
    else:
        raise ValueError(f"Unknown LLM_PROVIDER: {provider}")
