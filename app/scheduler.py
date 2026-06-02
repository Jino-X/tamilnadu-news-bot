import random
from datetime import datetime

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger

from app.config import settings
from app.services.news_service import news_service
from app.services.whatsapp_service import whatsapp_service
from app.utils.logger import get_logger

logger = get_logger(__name__)

scheduler = AsyncIOScheduler()


async def fetch_and_send_news() -> None:
    logger.info("Starting scheduled news fetch and send job")

    try:
        articles = await news_service.fetch_tamilnadu_news()

        if not articles:
            logger.info("No new articles to send")
            return

        sid = await whatsapp_service.send_news_update(articles)

        if sid:
            logger.info(f"Scheduled news update sent successfully. SID: {sid}")
        else:
            logger.warning("No message SID returned from WhatsApp service")

    except Exception as e:
        logger.error(f"Error in scheduled news job: {e}")


def start_scheduler() -> None:
    jitter_seconds = random.randint(-60, 60)

    scheduler.add_job(
        fetch_and_send_news,
        trigger=IntervalTrigger(
            hours=settings.news_interval_hours,
            jitter=abs(jitter_seconds),
        ),
        id="news_update_job",
        name="Fetch and Send Tamil Nadu News",
        replace_existing=True,
        next_run_time=datetime.now(),
    )

    scheduler.start()
    logger.info(
        f"Scheduler started. News updates every {settings.news_interval_hours} hour(s) "
        f"with ±60 seconds jitter"
    )


def stop_scheduler() -> None:
    if scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("Scheduler stopped")


def is_scheduler_running() -> bool:
    return scheduler.running
