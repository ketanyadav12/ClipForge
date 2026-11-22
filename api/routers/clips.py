import logging
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from api.db.session import get_db
from api.models.clip import Clip
from api.schemas.clip import ClipUpdate

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/clips", tags=["clips"])


@router.get("/{clip_id}/download")
def download_clip(clip_id: str, db: Session = Depends(get_db)):
    clip = db.query(Clip).filter(Clip.id == clip_id).first()
    if not clip:
        raise HTTPException(404, "Clip not found")
    if not clip.output_path or not Path(clip.output_path).exists():
        raise HTTPException(404, "Clip file not ready yet")
    return FileResponse(
        path=clip.output_path,
        filename=f"clip_{clip_id[:8]}.mp4",
        media_type="video/mp4",
    )


@router.get("/{clip_id}/thumbnail")
def clip_thumbnail(clip_id: str, db: Session = Depends(get_db)):
    clip = db.query(Clip).filter(Clip.id == clip_id).first()
    if not clip or not clip.thumbnail_path or not Path(clip.thumbnail_path).exists():
        raise HTTPException(404, "Thumbnail not ready")
    return FileResponse(clip.thumbnail_path, media_type="image/jpeg")


@router.patch("/{clip_id}")
def update_clip(
    clip_id: str,
    update: ClipUpdate,
    db: Session = Depends(get_db),
):
    clip = db.query(Clip).filter(Clip.id == clip_id).first()
    if not clip:
        raise HTTPException(404, "Clip not found")

    if update.caption_preset_id is not None:
        clip.caption_preset_id = update.caption_preset_id
    if update.music_volume is not None:
        clip.music_volume = max(0.0, min(1.0, update.music_volume))
    if update.start_time is not None:
        clip.start_time = update.start_time
    if update.end_time is not None:
        clip.end_time = update.end_time

    db.commit()
    db.refresh(clip)
    return {
        "id": clip.id,
        "caption_preset_id": clip.caption_preset_id,
        "music_volume": clip.music_volume,
        "status": clip.status,
    }


@router.post("/{clip_id}/render")
def re_render_clip(clip_id: str, db: Session = Depends(get_db)):
    """Trigger re-render (Phase 2 full implementation)."""
    clip = db.query(Clip).filter(Clip.id == clip_id).first()
    if not clip:
        raise HTTPException(404, "Clip not found")
    return {"message": "Re-render queued (Phase 2)", "clip_id": clip_id}
