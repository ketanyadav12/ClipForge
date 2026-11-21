import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.config import settings
from api.db.session import Base, engine
from api.routers import health, projects, clips, assets, auth
import api.models  # noqa: F401 -- registers all ORM models

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("clipforge.api")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Initializing database tables...")
    Base.metadata.create_all(bind=engine)
    logger.info("ClipForge API ready.")
    yield
    logger.info("ClipForge API shutting down.")


app = FastAPI(
    title="ClipForge API",
    version="0.1.0",
    description="AI-powered vertical clip generator",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(auth.router)
app.include_router(projects.router)
app.include_router(clips.router)
app.include_router(assets.router)


@app.get("/")
async def root():
    return {"message": "ClipForge API", "docs": "/docs", "health": "/health"}
