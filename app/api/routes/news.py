from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.db.models import MessageLog
from app.models.schemas import (
    MessageLogListResponse,
    MessageLogSchema,
    NewsArticle,
    NewsResponse,
    SendNowResponse,
)
from app.services.news_service import news_service
from app.services.whatsapp_service import whatsapp_service
from app.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/news", tags=["News"])


@router.get("/latest", response_model=NewsResponse)
async def get_latest_news(db: AsyncSession = Depends(get_db)) -> NewsResponse:
    try:
        articles = await news_service.fetch_tamilnadu_news(db)
        return NewsResponse(
            status="success",
            total_results=len(articles),
            articles=articles,
        )
    except Exception as e:
        logger.error(f"Error fetching latest news: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/send-now", response_model=SendNowResponse)
async def send_news_now(db: AsyncSession = Depends(get_db)) -> SendNowResponse:
    try:
        articles = await news_service.fetch_tamilnadu_news(db)

        if not articles:
            return SendNowResponse(
                status="success",
                message="No new articles to send",
                articles_sent=0,
            )

        sid = await whatsapp_service.send_news_update(articles)

        return SendNowResponse(
            status="success",
            message=f"Successfully sent {len(articles)} articles via WhatsApp",
            articles_sent=len(articles),
            twilio_sid=sid,
        )
    except Exception as e:
        logger.error(f"Error sending news: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/logs", response_model=MessageLogListResponse)
async def get_message_logs(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    db: AsyncSession = Depends(get_db),
) -> MessageLogListResponse:
    try:
        count_result = await db.execute(select(func.count(MessageLog.id)))
        total = count_result.scalar() or 0

        offset = (page - 1) * page_size
        result = await db.execute(
            select(MessageLog)
            .order_by(MessageLog.created_at.desc())
            .offset(offset)
            .limit(page_size)
        )
        logs = result.scalars().all()

        return MessageLogListResponse(
            total=total,
            page=page,
            page_size=page_size,
            logs=[MessageLogSchema.model_validate(log) for log in logs],
        )
    except Exception as e:
        logger.error(f"Error fetching message logs: {e}")
        raise HTTPException(status_code=500, detail=str(e))
