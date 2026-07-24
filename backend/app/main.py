import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from app.api import podcasts
from app.core.config import settings

app = FastAPI(
    title="PodFlow API",
    description="基于 NotebookLM 的 AI 播客生成平台 - 将网页、文本、视频转化为自然对话播客",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    from app.core.database import init_db
    os.makedirs(settings.STORAGE_DIR, exist_ok=True)
    os.makedirs(settings.NOTEBOOKLM_SESSION_DIR, exist_ok=True)
    await init_db()


# API 路由必须在静态文件处理器之前注册
app.include_router(podcasts.router, prefix="/api/podcasts", tags=["播客管理"])


@app.get("/api/health")
async def health_check():
    return {
        "状态": "正常运行",
        "版本": "0.1.0",
        "status": "ok",
        "version": "0.1.0",
    }


# 前端静态文件：作为兜底路由，放在所有 API 路由之后
_frontend_out = Path(__file__).resolve().parent.parent.parent / "frontend" / "out"

if _frontend_out.exists():
    @app.get("/{full_path:path}")
    async def serve_frontend(full_path: str):
        file_path = _frontend_out / full_path
        if file_path.exists() and file_path.is_file():
            return FileResponse(str(file_path))
        # SPA 回退：非文件路径返回 index.html
        index_path = _frontend_out / "index.html"
        if index_path.exists():
            return FileResponse(str(index_path))
        return FileResponse(str(_frontend_out / "index.html"))
