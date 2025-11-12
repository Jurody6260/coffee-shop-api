from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import auth, users
from app.db.session import async_engine
from app.db.base import Base

@asynccontextmanager # type: ignore
async def on_startup(app: FastAPI):
    # Create database tables (for demo purposes). In production use Alembic migrations.
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield

app = FastAPI(title="Coffee Shop - Users", docs_url="/docs", redoc_url=None, lifespan=on_startup)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(users.router, prefix="/users", tags=["users"])


@app.get("/healthcheck", summary="Health check", description="Simple healthcheck")
async def healthcheck():
    return {"status": "ok"}