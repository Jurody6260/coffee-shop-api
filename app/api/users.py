from fastapi import APIRouter, Depends, HTTPException
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.schemas.user import UserOut, UserUpdate
from app.crud import user as crud_user
from app.api.deps import get_current_active_user, admin_role_require

router = APIRouter()


@router.get("/me", summary="Get current user", description="Return current authenticated user")
async def read_me(current_user = Depends(get_current_active_user)):
    return current_user


@router.get("/", summary="List users", description="List users (admin only)")
async def list_users(db: AsyncSession = Depends(get_db), admin = Depends(admin_role_require)) -> List[UserOut]:
    users = await crud_user.list_users(db)
    return users # type: ignore


@router.get("/{user_id}", summary="Get user by id", description="Get user by id (admin only)")
async def get_user_by_id(user_id: int, db: AsyncSession = Depends(get_db), admin = Depends(admin_role_require)):
    user = await crud_user.get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.patch("/{user_id}", summary="Update user", description="Partial update user (admin only)")
async def update_user(user_id: int, user_in: UserUpdate, db: AsyncSession = Depends(get_db), admin = Depends(admin_role_require)):
    user = await crud_user.update_user(db, user_id, user_in)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.delete("/{user_id}", summary="Delete user", description="Delete user (admin only)")
async def delete_user(user_id: int, db: AsyncSession = Depends(get_db), admin = Depends(admin_role_require)):
    await crud_user.delete_user(db, user_id)
    return {"message": "User deleted"}

@router.post("/{user_id}/promote", summary="Promote user to admin", description="Promote user to admin role (for test only)")
async def promote_user_to_admin(user_id: int, db: AsyncSession = Depends(get_db)):
    user = await crud_user.get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.role = "admin"
    await db.commit()
    await db.refresh(user)
    return {"message": f"User {user.email} promoted to admin"}