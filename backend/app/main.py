import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.database import engine, Base
from app.routers import auth, images, analysis
import app.models  # noqa: F401 — register ORM models with Base.metadata


@asynccontextmanager
async def lifespan(application: FastAPI):
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


application = FastAPI(title="RadiologyAI API", version="1.0.0", lifespan=lifespan)

application.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

application.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")

application.include_router(auth.router, prefix="/api/auth", tags=["Auth"])
application.include_router(images.router, prefix="/api/images", tags=["Images"])
application.include_router(analysis.router, prefix="/api/analysis", tags=["Analysis"])


@application.get("/api/health")
async def health():
    return {"status": "ok"}