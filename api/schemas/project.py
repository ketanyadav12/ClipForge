from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ProjectCreate(BaseModel):
    source_type: str  # upload | youtube
    source_url: Optional[str] = None
    clip_length: str = "auto"  # 30 | 40 | 60 | auto
    rights_acknowledged: bool = False


class ProjectResponse(BaseModel):
    id: str
    source_type: str
    source_url: Optional[str]
    source_file_path: Optional[str]
    duration_seconds: Optional[int]
    clip_length: str
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ProjectListItem(BaseModel):
    id: str
    source_type: str
    source_url: Optional[str]
    clip_length: str
    status: str
    duration_seconds: Optional[int]
    created_at: datetime

    model_config = {"from_attributes": True}
