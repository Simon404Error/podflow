"""
播客 API 路由
提供播客的创建、查询、删除和音频流式传输
"""

import asyncio
import logging
import os
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.schemas import PodcastCreateRequest, PodcastResponse, PodcastListResponse
from app.core.database import get_db
from app.models.podcast import Podcast, PodcastStatus
from app.services.nlm_engine import get_engine, NLMPodcastEngine

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("", response_model=PodcastResponse, status_code=201)
async def create_podcast(
    req: PodcastCreateRequest,
    db: AsyncSession = Depends(get_db),
):
    """创建新的播客生成任务"""
    # 创建数据库记录
    podcast = Podcast(
        title=req.title,
        source_type=req.source_type,
        source_content=req.source_content,
        status=PodcastStatus.PENDING,
    )
    db.add(podcast)
    await db.commit()
    await db.refresh(podcast)

    # 异步启动生成任务（不阻塞响应）
    asyncio.create_task(_generate_in_background(podcast.id, req))

    return PodcastResponse.model_validate(podcast)


@router.get("", response_model=PodcastListResponse)
async def list_podcasts(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """获取播客列表"""
    total_result = await db.execute(select(func.count(Podcast.id)))
    total = total_result.scalar()

    result = await db.execute(
        select(Podcast)
        .order_by(Podcast.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    items = result.scalars().all()

    return PodcastListResponse(
        total=total,
        items=[PodcastResponse.model_validate(item) for item in items],
    )


@router.get("/{podcast_id}", response_model=PodcastResponse)
async def get_podcast(
    podcast_id: int,
    db: AsyncSession = Depends(get_db),
):
    """获取单个播客详情"""
    result = await db.execute(select(Podcast).where(Podcast.id == podcast_id))
    podcast = result.scalar_one_or_none()
    if not podcast:
        raise HTTPException(status_code=404, detail="播客不存在")
    return PodcastResponse.model_validate(podcast)


@router.get("/{podcast_id}/audio")
async def stream_audio(
    podcast_id: int,
    db: AsyncSession = Depends(get_db),
):
    """流式播放播客音频"""
    result = await db.execute(select(Podcast).where(Podcast.id == podcast_id))
    podcast = result.scalar_one_or_none()
    if not podcast:
        raise HTTPException(status_code=404, detail="播客不存在")
    if podcast.status != PodcastStatus.COMPLETED or not podcast.audio_path:
        raise HTTPException(status_code=400, detail="播客尚未生成完成")
    if not os.path.exists(podcast.audio_path):
        raise HTTPException(status_code=404, detail="音频文件不存在")

    return FileResponse(
        path=podcast.audio_path,
        media_type="audio/mpeg",
        filename=f"podcast_{podcast_id}.mp3",
    )


@router.delete("/{podcast_id}", status_code=204)
async def delete_podcast(
    podcast_id: int,
    db: AsyncSession = Depends(get_db),
):
    """删除播客"""
    result = await db.execute(select(Podcast).where(Podcast.id == podcast_id))
    podcast = result.scalar_one_or_none()
    if not podcast:
        raise HTTPException(status_code=404, detail="播客不存在")

    # 删除音频文件
    if podcast.audio_path and os.path.exists(podcast.audio_path):
        os.remove(podcast.audio_path)

    await db.delete(podcast)
    await db.commit()


async def _generate_in_background(podcast_id: int, req: PodcastCreateRequest):
    """后台异步生成播客"""
    from app.core.database import async_session

    async with async_session() as db:
        try:
            # 更新状态为处理中
            result = await db.execute(select(Podcast).where(Podcast.id == podcast_id))
            podcast = result.scalar_one()
            podcast.status = PodcastStatus.PROCESSING
            await db.commit()

            # 调用 NotebookLM 引擎生成播客
            engine = await get_engine()
            nlm_result = await engine.generate_podcast(
                source_type=req.source_type,
                source_content=req.source_content,
                title=req.title,
            )

            # 更新为完成状态
            await db.refresh(podcast)
            podcast.status = PodcastStatus.COMPLETED
            podcast.audio_path = nlm_result["audio_path"]
            podcast.duration_seconds = nlm_result["duration_seconds"]
            await db.commit()

            logger.info(f"Podcast {podcast_id} generated successfully")

        except Exception as e:
            logger.exception(f"Podcast {podcast_id} generation failed: {e}")
            result = await db.execute(select(Podcast).where(Podcast.id == podcast_id))
            podcast = result.scalar_one()
            podcast.status = PodcastStatus.FAILED
            podcast.error_message = str(e)
            await db.commit()
