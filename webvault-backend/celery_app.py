"""Celery application configuration for WebVault background tasks."""

import redis
from celery import Celery
from loguru import logger

from app.config import settings

# ─── Check Redis availability for Celery Broker ───
use_eager = False
broker_url = settings.celery_broker_url
result_backend = settings.celery_result_backend

try:
    # Attempt to ping Redis sync
    r = redis.from_url(settings.redis_url, socket_timeout=1.0)
    r.ping()
except Exception as e:
    logger.warning(
        f"Redis unavailable at {settings.redis_url} for Celery: {e}. "
        "Configuring Celery to run in-process eagerly (task_always_eager=True)."
    )
    use_eager = True
    broker_url = "memory://"
    result_backend = "cache+memory://"

celery = Celery(
    "webvault",
    broker=broker_url,
    backend=result_backend,
    include=[
        "app.tasks.crawl_tasks",
        "app.tasks.extraction_tasks",
        "app.tasks.ai_tasks",
        "app.tasks.index_tasks",
    ],
)

celery.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=100,
    task_soft_time_limit=1800,  # 30 minutes
    task_time_limit=3600,  # 1 hour
    task_always_eager=use_eager,
    task_routes={
        "app.tasks.crawl_tasks.*": {"queue": "crawl"},
        "app.tasks.extraction_tasks.*": {"queue": "extraction"},
        "app.tasks.ai_tasks.*": {"queue": "ai"},
        "app.tasks.index_tasks.*": {"queue": "index"},
    },
    task_default_queue="crawl",
)
