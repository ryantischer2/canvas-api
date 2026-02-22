"""Canvas API - Character-Consistent Illustration Platform."""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from .db import init_db
from .routers import characters_router, scenes_router
from .routers.draw import router as draw_router

DATA_DIR = Path(__file__).parent.parent / "data"


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database on startup."""
    await init_db()
    yield


app = FastAPI(
    title="Canvas API",
    description="API-first illustration platform with character consistency",
    version="0.1.0",
    lifespan=lifespan
)

# Static files for outputs
outputs_dir = DATA_DIR / "outputs"
outputs_dir.mkdir(parents=True, exist_ok=True)
app.mount("/outputs", StaticFiles(directory=str(outputs_dir)), name="outputs")

# Include routers
app.include_router(characters_router)
app.include_router(scenes_router)
app.include_router(draw_router)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "version": "0.1.0"}


@app.get("/")
async def root():
    """Root endpoint with API info."""
    return {
        "name": "Canvas API",
        "version": "0.1.0",
        "docs": "/docs",
        "health": "/health"
    }
