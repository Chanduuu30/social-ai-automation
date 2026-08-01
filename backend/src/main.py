"""
Main Entry Point for the Social AI Automation Platform FastAPI Application.
"""

from contextlib import asynccontextmanager
from typing import AsyncGenerator
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.src.api.v1 import api_v1_router
from backend.src.config.settings import get_settings
from backend.src.core.logging import setup_logging, logger
from backend.src.middleware.auth import SecurityHeaderMiddleware
from backend.src.scheduler.engine import SchedulerEngine


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan manager for startup and shutdown hooks."""
    settings = get_settings()
    setup_logging(settings)
    logger.info("Initializing Social AI Automation Platform Engine...")
    
    # Start APScheduler background engine
    scheduler_engine = SchedulerEngine.get_instance()
    scheduler_engine.start()
    
    yield
    
    # Shutdown APScheduler cleanly
    logger.info("Shutting down Social AI Automation Platform Engine...")
    scheduler_engine.shutdown()


settings = get_settings()

app = FastAPI(
    title=settings.APP_NAME,
    description="Enterprise Multi-Lingual AI Social Media Automation Engine",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# Security & CORS Middlewares
app.add_middleware(SecurityHeaderMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API v1 routers
app.include_router(api_v1_router, prefix=settings.API_V1_STR)


@app.get("/health", tags=["Health Check"])
async def health_check() -> dict:
    """System health check endpoint."""
    return {
        "status": "healthy",
        "service": settings.APP_NAME,
        "version": "0.1.0",
    }
