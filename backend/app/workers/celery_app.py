from celery import Celery
from app.config import settings

celery_app = Celery(
    "geolens",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
    include=["app.workers.tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    beat_schedule={
        "daily-briefing": {
            "task": "app.workers.tasks.daily_briefing_task",
            "schedule": 86400,  # every 24h
        },
        "ingest-prices": {
            "task": "app.workers.tasks.ingest_all_prices_task",
            "schedule": 3600,  # every hour
        },
    },
)
