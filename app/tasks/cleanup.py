from app.tasks.celery_app import celery
from app.db.session import async_engine
from sqlalchemy.ext.asyncio import AsyncSession
from app.crud import user as crud_user
from app.core.config import settings
import asyncio

@celery.task(name='app.tasks.cleanup.delete_unverified_users')
def delete_unverified_users():
    # Celery tasks run in a separate process. Use an async engine to perform DB operations.
    async def _inner():
        async with AsyncSession(async_engine) as session:
            await crud_user.delete_unverified_older_than(session, hours=settings.VERIFICATION_EXPIRATION_HOURS)

    asyncio.run(_inner())