from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class PodcastCreateRequest(BaseModel):
    title: str = "未命名播客"
    source_type: str  # url, text, youtube, pdf
    source_content: str  # URL 地址或文本内容


class PodcastResponse(BaseModel):
    id: int
    title: str
    source_type: str
    status: str
    audio_url: Optional[str] = None
    duration_seconds: Optional[int] = None
    error_message: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class PodcastListResponse(BaseModel):
    total: int
    items: list[PodcastResponse]
