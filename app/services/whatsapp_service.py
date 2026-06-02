import asyncio
from datetime import datetime
from functools import partial
from typing import List, Optional

from twilio.rest import Client

from app.config import settings
from app.db.database import AsyncSessionLocal
from app.db.models import MessageLog
from app.models.schemas import NewsArticle
from app.utils.logger import get_logger

logger = get_logger(__name__)


class WhatsAppService:
    def __init__(self):
        self.client = Client(settings.twilio_account_sid, settings.twilio_auth_token)
        self.from_number = settings.twilio_whatsapp_from
        self.default_to = settings.twilio_whatsapp_to

    def format_news_message(self, articles: List[NewsArticle]) -> str:
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        message_parts = [
            "📰 *Tamil Nadu News Update*",
            f"🕐 {current_time}",
            "",
        ]

        number_emojis = ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣", "9️⃣", "🔟"]

        for i, article in enumerate(articles):
            emoji = number_emojis[i] if i < len(number_emojis) else f"{i + 1}."
            description = article.description or "No description available"
            if len(description) > 150:
                description = description[:147] + "..."

            message_parts.extend(
                [
                    f"{emoji} *{article.title}*",
                    f"   {description}",
                    f"   🔗 {article.url}",
                    "",
                ]
            )

        message_parts.append("_Powered by NewsData.io_")

        return "\n".join(message_parts)

    async def send_whatsapp_message(
        self, to: Optional[str] = None, body: str = ""
    ) -> Optional[str]:
        recipient = to or self.default_to

        logger.info(f"Sending WhatsApp message to {recipient}")

        try:
            loop = asyncio.get_event_loop()
            message = await loop.run_in_executor(
                None,
                partial(
                    self.client.messages.create,
                    body=body,
                    from_=self.from_number,
                    to=recipient,
                ),
            )

            await self._log_message(
                recipient=recipient,
                message_body=body,
                status="sent",
                twilio_sid=message.sid,
            )

            logger.info(f"WhatsApp message sent successfully. SID: {message.sid}")
            return message.sid

        except Exception as e:
            error_message = str(e)
            logger.error(f"Failed to send WhatsApp message: {error_message}")

            await self._log_message(
                recipient=recipient,
                message_body=body,
                status="failed",
                error_message=error_message,
            )

            raise

    async def send_news_update(
        self, articles: List[NewsArticle], to: Optional[str] = None
    ) -> Optional[str]:
        if not articles:
            logger.warning("No articles to send")
            return None

        message_body = self.format_news_message(articles)
        return await self.send_whatsapp_message(to=to, body=message_body)

    async def _log_message(
        self,
        recipient: str,
        message_body: str,
        status: str,
        twilio_sid: Optional[str] = None,
        error_message: Optional[str] = None,
    ) -> None:
        async with AsyncSessionLocal() as db:
            log_entry = MessageLog(
                recipient=recipient,
                message_body=message_body[:5000],
                status=status,
                twilio_sid=twilio_sid,
                error_message=error_message,
            )
            db.add(log_entry)
            await db.commit()
            logger.debug(f"Message logged with status: {status}")


whatsapp_service = WhatsAppService()
