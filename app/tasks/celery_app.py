from celery import Celery
from app.core.config import settings

celery = Celery(
    "coffee_tasks",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

# You can configure periodic tasks here or use celery-beat service
celery.conf.beat_schedule = {
    'cleanup-unverified-every-day': {
        'task': 'app.tasks.cleanup.delete_unverified_users',
        'schedule': 60 * 60 * 24,  # every day
    },
}

celery.conf.update(timezone='UTC')
