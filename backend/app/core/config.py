from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "PodFlow"
    DEBUG: bool = False

    CORS_ORIGINS: list[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]

    DATABASE_URL: str = "sqlite+aiosqlite:///./podflow.db"
    REDIS_URL: str = "redis://localhost:6379/0"

    NOTEBOOKLM_SESSION_DIR: str = "./.nlm_sessions"

    STORAGE_DIR: str = "./storage"
    MAX_UPLOAD_SIZE_MB: int = 100

    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
