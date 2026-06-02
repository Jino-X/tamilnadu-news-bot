from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class NewsArticle(BaseModel):
    article_id: str
    title: str
    description: Optional[str] = None
    source: str
    url: str
    published_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class NewsResponse(BaseModel):
    status: str
    total_results: int
    articles: List[NewsArticle]


class MessageLogSchema(BaseModel):
    id: str
    recipient: str
    message_body: str
    status: str
    twilio_sid: Optional[str] = None
    error_message: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class MessageLogListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    logs: List[MessageLogSchema]


class HealthResponse(BaseModel):
    status: str
    timestamp: datetime
    scheduler_running: bool


class SendNowResponse(BaseModel):
    status: str
    message: str
    articles_sent: int
    twilio_sid: Optional[str] = None


class WebhookResponse(BaseModel):
    status: str
    message: str


class ErrorResponse(BaseModel):
    error: str
    detail: str
