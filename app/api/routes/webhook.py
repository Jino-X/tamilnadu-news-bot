from fastapi import APIRouter, Form, HTTPException

from app.models.schemas import WebhookResponse
from app.scheduler import fetch_and_send_news
from app.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/webhook", tags=["Webhook"])


@router.post("/twilio", response_model=WebhookResponse)
async def twilio_webhook(
    From: str = Form(...),
    Body: str = Form(...),
    MessageSid: str = Form(None),
    AccountSid: str = Form(None),
) -> WebhookResponse:
    logger.info(f"Received WhatsApp message from {From}: {Body}")

    message_body = Body.strip().upper()

    if message_body == "STOP":
        logger.info(f"User {From} requested to stop notifications")
        return WebhookResponse(
            status="success",
            message="You have been unsubscribed from news updates. Reply 'NEWS' to resubscribe.",
        )

    elif message_body == "NEWS":
        logger.info(f"User {From} requested immediate news update")
        try:
            await fetch_and_send_news()
            return WebhookResponse(
                status="success",
                message="News update sent! You will continue receiving hourly updates.",
            )
        except Exception as e:
            logger.error(f"Error sending news on demand: {e}")
            raise HTTPException(status_code=500, detail="Failed to send news update")

    elif message_body == "HELP":
        return WebhookResponse(
            status="success",
            message=(
                "Available commands:\n"
                "• NEWS - Get latest Tamil Nadu news immediately\n"
                "• STOP - Unsubscribe from updates\n"
                "• HELP - Show this help message"
            ),
        )

    else:
        return WebhookResponse(
            status="success",
            message=(
                "Thanks for your message! Reply with:\n"
                "• NEWS - Get latest news\n"
                "• STOP - Unsubscribe\n"
                "• HELP - Show commands"
            ),
        )
