import pytest
from datetime import datetime
from unittest.mock import AsyncMock, MagicMock, patch

from app.models.schemas import NewsArticle
from app.services.whatsapp_service import WhatsAppService


@pytest.fixture
def whatsapp_service():
    with patch("app.services.whatsapp_service.settings") as mock_settings:
        mock_settings.twilio_account_sid = "test_sid"
        mock_settings.twilio_auth_token = "test_token"
        mock_settings.twilio_whatsapp_from = "whatsapp:+14155238886"
        mock_settings.twilio_whatsapp_to = "whatsapp:+911234567890"

        with patch("app.services.whatsapp_service.Client") as mock_client:
            service = WhatsAppService()
            service.client = mock_client.return_value
            yield service


@pytest.fixture
def sample_articles():
    return [
        NewsArticle(
            article_id="1",
            title="Breaking News: Important Event",
            description="This is a detailed description of the important event that happened today.",
            source="Test Source",
            url="https://example.com/news/1",
            published_at=datetime.now(),
        ),
        NewsArticle(
            article_id="2",
            title="Sports Update: Team Wins Championship",
            description="The local team won the championship in an exciting final match.",
            source="Sports Daily",
            url="https://example.com/news/2",
            published_at=datetime.now(),
        ),
    ]


def test_format_news_message(whatsapp_service, sample_articles):
    message = whatsapp_service.format_news_message(sample_articles)

    assert "📰 *Tamil Nadu News Update*" in message
    assert "🕐" in message
    assert "1️⃣ *Breaking News: Important Event*" in message
    assert "2️⃣ *Sports Update: Team Wins Championship*" in message
    assert "https://example.com/news/1" in message
    assert "https://example.com/news/2" in message
    assert "_Powered by NewsData.io_" in message


def test_format_news_message_truncates_long_description(whatsapp_service):
    long_description = "A" * 200
    articles = [
        NewsArticle(
            article_id="1",
            title="Test",
            description=long_description,
            source="Source",
            url="https://example.com",
        ),
    ]

    message = whatsapp_service.format_news_message(articles)

    assert "..." in message
    assert long_description not in message


def test_format_news_message_handles_none_description(whatsapp_service):
    articles = [
        NewsArticle(
            article_id="1",
            title="Test",
            description=None,
            source="Source",
            url="https://example.com",
        ),
    ]

    message = whatsapp_service.format_news_message(articles)

    assert "No description available" in message


@pytest.mark.asyncio
async def test_send_whatsapp_message_success(whatsapp_service):
    mock_message = MagicMock()
    mock_message.sid = "SM123456789"

    with patch.object(
        whatsapp_service.client.messages, "create", return_value=mock_message
    ):
        with patch.object(whatsapp_service, "_log_message", new_callable=AsyncMock):
            with patch("asyncio.get_event_loop") as mock_loop:
                mock_loop.return_value.run_in_executor = AsyncMock(
                    return_value=mock_message
                )

                sid = await whatsapp_service.send_whatsapp_message(
                    to="whatsapp:+911234567890", body="Test message"
                )

                assert sid == "SM123456789"


@pytest.mark.asyncio
async def test_send_news_update_with_articles(whatsapp_service, sample_articles):
    with patch.object(
        whatsapp_service, "send_whatsapp_message", new_callable=AsyncMock
    ) as mock_send:
        mock_send.return_value = "SM123456789"

        sid = await whatsapp_service.send_news_update(sample_articles)

        assert sid == "SM123456789"
        mock_send.assert_called_once()


@pytest.mark.asyncio
async def test_send_news_update_no_articles(whatsapp_service):
    with patch.object(
        whatsapp_service, "send_whatsapp_message", new_callable=AsyncMock
    ) as mock_send:
        sid = await whatsapp_service.send_news_update([])

        assert sid is None
        mock_send.assert_not_called()
