"""Stage 2: Transcribe video audio with faster-whisper (word-level timestamps)."""
import logging
import os

logger = logging.getLogger(__name__)


def transcribe(project_id: str, video_path: str) -> dict:
    from faster_whisper import WhisperModel

    model_size = os.getenv("WHISPER_MODEL_SIZE", "small")
    device = os.getenv("WHISPER_DEVICE", "cpu")
    compute = "int8" if device == "cpu" else "float16"

    logger.info(f"[{project_id}] Loading Whisper model '{model_size}' on {device}")
    model = WhisperModel(model_size, device=device, compute_type=compute)

    logger.info(f"[{project_id}] Transcribing {video_path}")
    segments, info = model.transcribe(
        video_path,
        word_timestamps=True,
        vad_filter=True,          # skip silence
        vad_parameters={"min_silence_duration_ms": 500},
    )

    words: list[dict] = []
    text_parts: list[str] = []

    for seg in segments:
        text_parts.append(seg.text.strip())
        if seg.words:
            for w in seg.words:
                word_text = w.word.strip()
                if word_text:
                    words.append({
                        "word": word_text,
                        "start": round(float(w.start), 3),
                        "end": round(float(w.end), 3),
                        "confidence": round(float(w.probability), 3),
                    })

    logger.info(f"[{project_id}] Got {len(words)} words, lang={info.language}")
    return {
        "words": words,
        "full_text": " ".join(text_parts),
        "duration": float(info.duration),
        "language": info.language,
    }
