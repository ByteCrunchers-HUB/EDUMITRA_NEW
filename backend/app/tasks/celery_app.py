from celery import Celery
from app.core.config import get_settings

settings = get_settings()

celery_app = Celery(
    "edumitra_workers",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)
celery_app.conf.task_serializer = "json"
celery_app.conf.result_serializer = "json"
celery_app.conf.accept_content = ["json"]
