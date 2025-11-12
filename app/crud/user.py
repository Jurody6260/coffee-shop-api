from sqlalchemy.future import select
from sqlalchemy import delete, update
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate
from app.core.security import get_password_hash
from datetime import datetime, timedelta
import secrets


async def get_user_by_email(db: AsyncSession, email: str):
    q = await db.execute(select(User).where(User.email == email))
    return q.scalars().first()


async def get_user(db: AsyncSession, user_id: int):
    q = await db.execute(select(User).where(User.id == user_id))
    return q.scalars().first()


async def create_user(db: AsyncSession, user_in: UserCreate):
    hashed_password = get_password_hash(user_in.password)
    verification_code = secrets.token_urlsafe(16)
    user = User(
        email=user_in.email,
        hashed_password=hashed_password,
        first_name=user_in.first_name,
        last_name=user_in.last_name,
        is_verified=False,
        verification_code=verification_code,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


async def verify_user(db: AsyncSession, email: str, code: str):
    q = await db.execute(select(User).where(User.email == email))
    user = q.scalars().first()
    if not user:
        return None
    if user.verification_code != code:
        return None
    user.is_verified = True
    user.verification_code = None
    await db.commit()
    await db.refresh(user)
    return user


async def authenticate_user(db: AsyncSession, email: str, password: str, verify_password_fn):
    user = await get_user_by_email(db, email)
    if not user:
        return None
    if not verify_password_fn(password, user.hashed_password):
        return None
    return user


async def list_users(db: AsyncSession, skip: int = 0, limit: int = 100):
    q = await db.execute(select(User).offset(skip).limit(limit))
    return q.scalars().all()

async def update_user(db: AsyncSession, user_id: int, user_in: UserUpdate):
    q = await db.execute(select(User).where(User.id == user_id))
    user = q.scalars().first()
    if not user:
        return None
    for field, value in user_in.model_dump(exclude_unset=True).items():
        setattr(user, field, value)
    await db.commit()
    await db.refresh(user)
    return user


async def delete_user(db: AsyncSession, user_id: int):
    await db.execute(delete(User).where(User.id == user_id))
    await db.commit()


async def delete_unverified_older_than(db: AsyncSession, hours: int):
    """Delete users who are not verified and older than given hours."""
    cutoff = datetime.now() - timedelta(hours=hours)
    await db.execute(delete(User).where(User.is_verified == False).where(User.created_at < cutoff))
    await db.commit()