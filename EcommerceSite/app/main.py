from fastapi import FastAPI, Request, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from contextlib import asynccontextmanager
import os

from app.config import get_settings
from app.database import create_tables
from app.api import public, auth, admin

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup: Create database tables
    await create_tables()
    yield
    # Shutdown: cleanup if needed


# Create FastAPI app with lifespan
app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description="Modern E-commerce Website with FastAPI and Azure deployment ready",
    lifespan=lifespan
)

# Mount static files
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
static_dir = os.path.join(BASE_DIR, "app", "static")
app.mount("/static", StaticFiles(directory=static_dir), name="static")

# Configure Jinja2 templates
templates_dir = os.path.join(BASE_DIR, "app", "templates")
templates = Jinja2Templates(directory=templates_dir)

# Include API routers
app.include_router(public.router, prefix="", tags=["public"])
app.include_router(auth.router, prefix="/auth", tags=["auth"])  # Changed from /api/auth to /auth
app.include_router(admin.router, prefix="/admin", tags=["admin"])  # Changed from /api/admin to /admin


@app.get("/test")
async def test_endpoint():
    """Simple test endpoint."""
    return {"message": "Server is working!", "status": "ok"}


@app.get("/health")
async def health_check():
    """Health check endpoint for Azure deployment."""
    return {"status": "healthy", "app": settings.app_name}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug
    )