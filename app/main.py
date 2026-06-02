from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import health, news, webhook
from app.config import settings
from app.db.database import create_tables
from app.scheduler import start_scheduler, stop_scheduler
from app.utils.logger import get_logger, setup_logger

setup_logger()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting Tamil Nadu News Bot...")

    await create_tables()
    logger.info("Database tables created/verified")

    start_scheduler()
    logger.info("Scheduler started")

    yield

    stop_scheduler()
    logger.info("Scheduler stopped")
    logger.info("Tamil Nadu News Bot shutdown complete")


app = FastAPI(
    title="Tamil Nadu News Bot",
    description="A WhatsApp bot that sends hourly Tamil Nadu news updates",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if settings.is_development else [],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if settings.is_production:
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=["*"],
    )


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = datetime.now()

    response = await call_next(request)

    duration = (datetime.now() - start_time).total_seconds() * 1000
    logger.info(
        f"{request.method} {request.url.path} - {response.status_code} - {duration:.2f}ms"
    )

    return response


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "detail": str(exc) if settings.is_development else "An unexpected error occurred",
        },
    )


app.include_router(health.router)
app.include_router(news.router, prefix="/api/v1")
app.include_router(webhook.router, prefix="/api/v1")


@app.get("/")
async def root():
    return {
        "name": "Tamil Nadu News Bot",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=settings.is_development,
    )
