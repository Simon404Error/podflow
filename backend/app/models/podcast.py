import enum
from datetime import datetime

from sqlalchemy import Column, Integer, String, DateTime, Enum, Text
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


class PodcastStatus(str, enum.Enum):
    PENDING = "pending"           # 已提交，等待处理
    PROCESSING = "processing"     # 正在处理来源内容
    GENERATING = "generating"     # 正在生成播客音频
    COMPLETED = "completed"       # 生成完成
    FAILED = "failed"             # 生成失败


class Podcast(Base):
    __tablename__ = "podcasts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(500), nullable=False, default="未命名播客")
    source_type = Column(String(50), nullable=False)  # url, pdf, text, youtube
    source_content = Column(Text, nullable=False)      # 来源内容/URL
    status = Column(Enum(PodcastStatus), default=PodcastStatus.PENDING, nullable=False)
    audio_path = Column(String(1000), nullable=True)   # 生成的音频文件路径
    duration_seconds = Column(Integer, nullable=True)  # 音频时长（秒）
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
