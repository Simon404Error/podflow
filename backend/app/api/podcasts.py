"""
播客 API 路由
提供播客的创建、查询、删除和音频流式传输
"""

import asyncio
import logging
import os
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

# 常见英文错误的中文翻译
_ERROR_TRANSLATIONS = {
    "quota": "NotebookLM 使用配额已用完，请稍后再试",
    "auth": "NotebookLM 认证失败，请重新登录 Google 账号",
    "token": "NotebookLM 认证失败，请重新登录 Google 账号",
    "timeout": "生成超时，内容可能过长，请尝试缩短后重试",
    "network": "网络连接失败，请检查网络后重试",
    "rate limit": "请求过于频繁，请稍等片刻再试",
    "not found": "来源内容无法访问，请检查链接是否有效",
    "permission": "没有访问权限，请检查 Google 账号设置",
    "session": "登录会话已过期，请重新登录",
    "cookie": "登录会话已过期，请重新登录",
}


def _translate_error(error: str) -> str:
    """将英文错误信息翻译为中文用户友好提示"""
    error_lower = error.lower()
    for keyword, chinese_msg in _ERROR_TRANSLATIONS.items():
        if keyword in error_lower:
            return chinese_msg
    return f"生成失败，请稍后重试"


@router.post(
    "",
    response_model=PodcastResponse,
    status_code=201,
    summary="创建播客生成任务",
    description="提交网页链接、文本内容或 YouTube 视频，后台自动调用 NotebookLM 生成 AI 对谈播客。",
)
async def create_podcast(
    req: PodcastCreateRequest,
    db: AsyncSession = Depends(get_db),
):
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


@router.get(
    "",
    response_model=PodcastListResponse,
    summary="获取播客列表",
    description="按创建时间倒序返回所有播客，支持分页。",
)
async def list_podcasts(
    page: int = Query(default=1, ge=1, description="页码，从 1 开始"),
    page_size: int = Query(default=20, ge=1, le=100, description="每页数量，最多 100"),
    db: AsyncSession = Depends(get_db),
):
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


@router.get(
    "/{podcast_id}",
    response_model=PodcastResponse,
    summary="查看播客详情",
    description="根据播客 ID 获取单个播客的详细信息，包括生成状态。",
)
async def get_podcast(
    podcast_id: int,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Podcast).where(Podcast.id == podcast_id))
    podcast = result.scalar_one_or_none()
    if not podcast:
        raise HTTPException(status_code=404, detail="播客不存在")
    return PodcastResponse.model_validate(podcast)


@router.get(
    "/{podcast_id}/audio",
    summary="播放 / 下载音频",
    description="获取已生成播客的 MP3 音频文件，浏览器将直接播放或下载。",
)
async def stream_audio(
    podcast_id: int,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Podcast).where(Podcast.id == podcast_id))
    podcast = result.scalar_one_or_none()
    if not podcast:
        raise HTTPException(status_code=404, detail="播客不存在")
    if podcast.status != PodcastStatus.COMPLETED or not podcast.audio_path:
        raise HTTPException(status_code=400, detail="播客尚未生成完成，请等待结束后再试")
    if not os.path.exists(podcast.audio_path):
        raise HTTPException(status_code=404, detail="音频文件已被清理，请重新生成")

    return FileResponse(
        path=podcast.audio_path,
        media_type="audio/mpeg",
        filename=f"podcast_{podcast_id}.mp3",
    )


@router.delete(
    "/{podcast_id}",
    status_code=204,
    summary="删除播客",
    description="删除指定播客及其音频文件。此操作不可撤销。",
)
async def delete_podcast(
    podcast_id: int,
    db: AsyncSession = Depends(get_db),
):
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

            logger.info(f"播客 {podcast_id} 生成成功")

        except Exception as e:
            logger.exception(f"播客 {podcast_id} 生成失败: {e}")
            result = await db.execute(select(Podcast).where(Podcast.id == podcast_id))
            podcast = result.scalar_one()
            podcast.status = PodcastStatus.FAILED
            podcast.error_message = _translate_error(str(e))
            await db.commit()
