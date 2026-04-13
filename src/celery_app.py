from celery import Celery
from src.config import Settings

celery_app = Celery(
    "news_app",
    broker=Settings.REDIS_URL,
    backend=Settings.REDIS_URL,
    include=["src.tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Almaty",
    enable_utc=True,
)