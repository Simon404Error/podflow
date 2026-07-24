"""
NotebookLM 播客生成引擎
基于 notebooklm-py 实现的自动化播客生成服务
"""

import asyncio
import logging
import os
import time
from pathlib import Path
from typing import Optional

from notebooklm import NotebookLMClient

from app.core.config import settings

logger = logging.getLogger(__name__)


class NLMPodcastEngine:
    """封装 NotebookLM 的播客生成流程"""

    def __init__(self, session_dir: Optional[str] = None):
        self._session_dir = session_dir or settings.NOTEBOOKLM_SESSION_DIR
        self._client: Optional[NotebookLMClient] = None

    async def _get_client(self) -> NotebookLMClient:
        if self._client is None:
            os.makedirs(self._session_dir, exist_ok=True)
            storage_path = Path(self._session_dir) / "session.json"
            if storage_path.exists():
                self._client = await NotebookLMClient.from_storage(
                    storage_dir=self._session_dir
                )
            else:
                self._client = await NotebookLMClient.from_storage(
                    storage_dir=self._session_dir
                )
        return self._client

    async def generate_podcast(
        self,
        source_type: str,
        source_content: str,
        title: str = "AI 播客",
        instructions: str = "制作一期深入讨论的播客，风格生动有趣",
    ) -> dict:
        """生成播客音频，返回 {'audio_path': ..., 'duration': ...}"""
        client = await self._get_client()

        # 1. 创建 Notebook
        nb = await client.notebooks.create(title)
        logger.info(f"Created notebook: {nb.id}")

        # 2. 添加来源
        if source_type == "url":
            await client.sources.add_url(nb.id, source_content, wait=True)
        elif source_type == "text":
            await client.sources.add_text(nb.id, title, source_content, wait=True)
        elif source_type == "youtube":
            await client.sources.add_url(nb.id, source_content, wait=True)
        else:
            # 默认当作 URL 处理
            await client.sources.add_url(nb.id, source_content, wait=True)

        logger.info(f"Source added to notebook {nb.id}")

        # 3. 生成音频概述
        status = await client.artifacts.generate_audio(
            nb.id, instructions=instructions
        )
        logger.info(f"Audio generation started, task: {status.task_id}")

        # 4. 等待生成完成
        await client.artifacts.wait_for_completion(nb.id, status.task_id)

        # 5. 下载音频
        storage_dir = Path(settings.STORAGE_DIR) / "audio"
        storage_dir.mkdir(parents=True, exist_ok=True)

        filename = f"podcast_{int(time.time())}.mp3"
        output_path = str(storage_dir / filename)

        await client.artifacts.download_audio(nb.id, output_path)
        logger.info(f"Audio downloaded to {output_path}")

        # 6. 清理 notebook（可选：保留供后续查阅）
        # 这里选择保留，用户可以通过 NotebookLM 网页端查看

        file_size = os.path.getsize(output_path)
        # 粗略估算时长：MP3 约 1MB/分钟（128kbps 下）
        estimated_duration = int(file_size / (128 * 1024 / 8))

        return {
            "audio_path": output_path,
            "duration_seconds": estimated_duration,
            "notebook_id": nb.id,
        }

    async def close(self):
        if self._client:
            await self._client.close()
            self._client = None


# 全局单例
_engine: Optional[NLMPodcastEngine] = None


async def get_engine() -> NLMPodcastEngine:
    global _engine
    if _engine is None:
        _engine = NLMPodcastEngine()
    return _engine
