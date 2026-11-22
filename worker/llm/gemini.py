"""Gemini LLM adapter — uses google-generativeai."""
import json
import logging
import os
import re

from worker.llm.base import BaseLLMAdapter

logger = logging.getLogger(__name__)


def _get_range(clip_length: str) -> tuple[int, int, int]:
    defaults = {
        "30": (30, 25, 35),
        "40": (40, 35, 45),
        "60": (60, 50, 65),
        "auto": (40, 20, 65),
    }
    return defaults.get(clip_length, (40, 20, 65))


class GeminiAdapter(BaseLLMAdapter):
    def __init__(self, api_key: str, model: str = "gemini-1.5-flash"):
        self.api_key = api_key
        self.model_name = model

    def select_clips(
        self,
        transcript_text: str,
        words: list[dict],
        duration: float,
        clip_length: str,
    ) -> list[dict]:
        import google.generativeai as genai
        genai.configure(api_key=self.api_key)
        model = genai.GenerativeModel(self.model_name)

        target, min_dur, max_dur = _get_range(clip_length)

        # Truncate very long transcripts
        text = transcript_text[:10000]
        if len(transcript_text) > 10000:
            text += "\n[... transcript truncated ...]"

        prompt = f"""You are a viral short-form video expert.

VIDEO: {duration:.0f}s long | Target clip: {target}s each ({min_dur}-{max_dur}s acceptable)

TRANSCRIPT:
{text}

Select 3-5 of the BEST segments to cut as viral vertical clips.
Choose moments with: strong hooks, emotional peaks, punchlines, surprising reveals, or clear value.

Return ONLY a valid JSON object (no markdown, no explanation):
{{
  "clips": [
    {{
      "start": <seconds as float>,
      "end": <seconds as float>,
      "hook_title": "<max 60 chars — catchy, specific title>",
      "virality_score": <0-100 integer>,
      "reason": "<max 150 chars — why this segment works>",
      "mood": "<one of: energetic, calm, happy, dramatic, funny, motivational, educational>",
      "key_moments": [{{"time": <seconds>, "type": "<punchline|emphasis|transition|reveal>"}}]
    }}
  ]
}}

Rules:
- Each clip MUST be {min_dur}-{max_dur} seconds long
- Clips must NOT overlap
- Times must be within 0 and {duration}
- Pick segments that make sense standalone without prior context"""

        try:
            response = model.generate_content(
                prompt,
                generation_config=genai.GenerationConfig(
                    temperature=0.3,
                    response_mime_type="application/json",
                ),
            )
            raw = response.text.strip()
        except Exception as e:
            logger.error(f"Gemini API call failed: {e}")
            raise

        # Strip markdown fences if present
        raw = re.sub(r"^```(?:json)?\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)

        try:
            data = json.loads(raw)
        except json.JSONDecodeError as e:
            logger.error(f"Gemini JSON parse error: {e}\nRaw: {raw[:300]}")
            return []

        validated = []
        for c in data.get("clips", []):
            try:
                start = float(c["start"])
                end = float(c["end"])
                if end > start and 0 <= start < duration:
                    validated.append(c)
            except (KeyError, TypeError, ValueError):
                continue

        logger.info(f"Gemini returned {len(validated)} valid clips")
        return validated
