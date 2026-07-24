from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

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
    import os
    os.makedirs(settings.STORAGE_DIR, exist_ok=True)
    os.makedirs(settings.NOTEBOOKLM_SESSION_DIR, exist_ok=True)
    await init_db()


app.include_router(podcasts.router, prefix="/api/podcasts", tags=["播客管理"])


@app.get("/api/health")
async def health_check():
    return {
        "状态": "正常运行",
        "版本": "0.1.0",
        "status": "ok",
        "version": "0.1.0",
    }
