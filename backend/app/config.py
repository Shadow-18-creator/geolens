from pydantic_settings import BaseSettings
from typing import Literal


class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite+aiosqlite:///./geolens.db"
    REDIS_URL: str = "redis://localhost:6380/0"
    MINIO_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin123"
    MINIO_BUCKET: str = "geolens"
    MINIO_SECURE: bool = False
    OPENAI_API_KEY: str = ""
    ANTHROPIC_API_KEY: str = ""
    GOOGLE_API_KEY: str = ""
    HF_API_TOKEN: str = ""
    FINBERT_API_URL: str = ""  # Optional Colab/Kaggle tunnel URL for ProsusAI/finbert
    POLYGON_API_KEY: str = ""
    FINNHUB_API_KEY: str = ""
    JWT_SECRET: str = "change-me-in-production-32-chars-min"
    ENVIRONMENT: Literal["development", "staging", "production"] = "development"
    CLASSIFIER_MODEL: str = "gpt-4o-mini"
    SYNTHESIZER_MODEL: str = "gpt-4o"
    EMBEDDING_MODEL: str = "text-embedding-3-small"
    EMBEDDING_DIM: int = 1536
    DEFAULT_DAILY_TOKEN_LIMIT: int = 50000
    MAX_REPORT_TOKENS: int = 80000
    REPORT_CACHE_HOURS: int = 24

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
