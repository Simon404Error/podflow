from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class PodcastCreateRequest(BaseModel):
    """创建播客的请求体"""
    title: str = Field(
        default="未命名播客",
        description="播客标题，用于在库中识别",
        max_length=500,
    )
    source_type: str = Field(
        ...,
        description="内容来源类型：url（网页链接）、text（文本内容）、youtube（YouTube 视频）",
        examples=["url", "text", "youtube"],
    )
    source_content: str = Field(
        ...,
        description="来源内容：网页 URL 地址、纯文本内容或 YouTube 视频链接",
    )


class PodcastResponse(BaseModel):
    """播客的响应体"""
    id: int = Field(description="播客唯一标识")
    title: str = Field(description="播客标题")
    source_type: str = Field(description="内容来源类型")
    status: str = Field(description="当前状态：pending=等待中、processing=处理来源、generating=生成中、completed=已完成、failed=失败")
    audio_url: Optional[str] = Field(default=None, description="音频文件的访问路径")
    duration_seconds: Optional[int] = Field(default=None, description="音频时长（秒）")
    error_message: Optional[str] = Field(default=None, description="失败时的错误信息")
    created_at: datetime = Field(description="创建时间")
    updated_at: datetime = Field(description="最后更新时间")

    class Config:
        from_attributes = True


class PodcastListResponse(BaseModel):
    """播客列表响应"""
    total: int = Field(description="播客总数")
    items: list[PodcastResponse] = Field(description="当前页的播客列表")
