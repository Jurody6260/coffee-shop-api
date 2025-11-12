from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.schemas.user import UserCreate, Token
from app.crud import user as crud_user
from app.core.security import (
    create_access_token,
    create_refresh_token,
    verify_password,
)
from app.services.email import send_verification
from datetime import timedelta

router = APIRouter()


@router.post("/signup", summary="Register user", description="Register a new user")
async def signup(user_in: UserCreate, db: AsyncSession = Depends(get_db)):
    existing = await crud_user.get_user_by_email(db, user_in.email)
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    user = await crud_user.create_user(db, user_in)

    # send verification code (fake) — implementation prints code to console
    await send_verification(user_in.email, str(user.verification_code))

    return {"message": "User created. Please verify your email."}


@router.post("/login", summary="Login", description="Authenticate and get tokens")
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)) -> Token:
    user = await crud_user.authenticate_user(db, form_data.username, form_data.password, verify_password)
    if not user:
        raise HTTPException(status_code=400, detail="Incorrect email or password")
    access_token = create_access_token(subject=str(user.id))
    refresh_token = create_refresh_token(subject=str(user.id))
    return Token(access_token=access_token, refresh_token=refresh_token, token_type="bearer")


@router.post("/refresh", summary="Refresh token", description="Get a new access token using a refresh token")
async def refresh(token: str, db: AsyncSession = Depends(get_db)):
    try:
        payload = create_refresh_token  # placeholder guard - decode below
        from app.core.security import decode_token
        payload = decode_token(token)
        if payload.get("type") != "refresh":
            raise Exception("Not a refresh token")
        sub = payload.get("sub")
        if not sub:
            raise Exception("No subject in token")
        user_id = int(sub)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    user = await crud_user.get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    access_token = create_access_token(subject=str(user.id))
    return {"access_token": access_token}


@router.post("/verify", summary="Verify user", description="Verify email using code")
async def verify(email: str, code: str, db: AsyncSession = Depends(get_db)):
    user = await crud_user.verify_user(db, email, code)
    if not user:
        raise HTTPException(status_code=400, detail="Invalid email or code")
    return {"message": "User verified"}