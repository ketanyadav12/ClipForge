"""Claude (Anthropic) LLM adapter."""
import json
import logging
import re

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
        import anthropic
        client = anthropic.Anthropic(api_key=self.api_key)

        defaults = {"30": (30,25,35), "40": (40,35,45), "60": (60,50,65), "auto": (40,20,65)}
        target, min_dur, max_dur = defaults.get(clip_length, (40, 20, 65))
        text = transcript_text[:10000]

        prompt = f"""You are a viral short-form video expert.

VIDEO: {duration:.0f}s long | Target clip: {target}s ({min_dur}-{max_dur}s acceptable)

TRANSCRIPT:
{text}

Select 3-5 best segments as viral vertical clips. Return ONLY valid JSON:
{{"clips":[{{"start":float,"end":float,"hook_title":"str","virality_score":int,"reason":"str","mood":"str","key_moments":[{{"time":float,"type":"str"}}]}}]}}

Rules: clips {min_dur}-{max_dur}s, no overlap, within 0-{duration}s."""

        try:
            message = client.messages.create(
                model=self.model,
                max_tokens=2048,
                messages=[{"role": "user", "content": prompt}],
            )
            raw = message.content[0].text.strip()
        except Exception as e:
            logger.error(f"Claude API call failed: {e}")
            raise

        raw = re.sub(r"^```(?:json)?\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)

        try:
            data = json.loads(raw)
        except json.JSONDecodeError as e:
            logger.error(f"Claude JSON parse error: {e}")
            return []

        validated = []
        for c in data.get("clips", []):
            try:
                if float(c["end"]) > float(c["start"]) >= 0:
                    validated.append(c)
            except (KeyError, TypeError, ValueError):
                continue
        return validated
