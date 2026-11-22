from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ClipResponse(BaseModel):
    id: str
    project_id: str
    start_time: float
    end_time: float
    duration: float
    hook_title: Optional[str]
    virality_score: int
    mood: Optional[str]
    caption_preset_id: str
    music_volume: float
    status: str
    download_url: Optional[str]
    thumbnail_url: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


class ClipUpdate(BaseModel):
    caption_preset_id: Optional[str] = None
    music_volume: Optional[float] = None
    start_time: Optional[float] = None
    end_time: Optional[float] = None
