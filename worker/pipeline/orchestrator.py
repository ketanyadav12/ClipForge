"""
Pipeline orchestrator -- chains all processing stages.
Phase 0: stub only. Phase 1 will implement real stages.
"""
import logging

logger = logging.getLogger(__name__)

STAGES = [
    "ingest",
    "transcribe",
    "select",
    "reframe",
    "caption",
    "audio_mix",
    "export",
]


def run_pipeline(project_id: str, options: dict) -> dict:
    """
    Entry point called by RQ worker.
    Returns a summary dict when complete.
    """
    logger.info(f"[{project_id}] Pipeline started (stub -- Phase 0)")
    for stage in STAGES:
        logger.info(f"[{project_id}] Stage: {stage} -- not yet implemented")
    return {"project_id": project_id, "status": "stub", "clips": []}
