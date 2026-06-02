import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from httpx import AsyncClient, ASGITransport

from app.models.schemas import NewsArticle


@pytest.fixture
def sample_articles():
    return [
        NewsArticle(
            article_id="1",
            title="Test Article",
            description="Test Description",
            source="Test Source",
            url="https://example.com/1",
        ),
    ]


@pytest.fixture
def mock_settings():
    with patch("app.config.settings") as mock:
        mock.app_env = "development"
        mock.app_host = "0.0.0.0"
        mock.app_port = 8000
        mock.secret_key = "test-secret-key"
        mock.newsdata_api_key = "test_api_key"
        mock.newsdata_base_url = "https://newsdata.io/api/1/news"
        mock.news_country = "in"
        mock.news_language = "ta,en"
        mock.news_query = "Tamil Nadu"
        mock.news_max_results = 5
        mock.twilio_account_sid = "test_sid"
        mock.twilio_auth_token = "test_token"
        mock.twilio_whatsapp_from = "whatsapp:+14155238886"
        mock.twilio_whatsapp_to = "whatsapp:+911234567890"
        mock.news_interval_hours = 1
        mock.database_url = "sqlite+aiosqlite:///./test_news_bot.db"
        mock.is_development = True
        mock.is_production = False
        yield mock


@pytest.mark.asyncio
async def test_health_endpoint(mock_settings):
    with patch("app.main.create_tables", new_callable=AsyncMock):
        with patch("app.main.start_scheduler"):
            with patch("app.main.stop_scheduler"):
                with patch("app.scheduler.is_scheduler_running", return_value=True):
                    from app.main import app

                    transport = ASGITransport(app=app)
                    async with AsyncClient(
                        transport=transport, base_url="http://test"
                    ) as client:
                        response = await client.get("/health")

                        assert response.status_code == 200
                        data = response.json()
                        assert data["status"] == "ok"
                        assert "timestamp" in data
                        assert "scheduler_running" in data


@pytest.mark.asyncio
async def test_root_endpoint(mock_settings):
    with patch("app.main.create_tables", new_callable=AsyncMock):
        with patch("app.main.start_scheduler"):
            with patch("app.main.stop_scheduler"):
                from app.main import app

                transport = ASGITransport(app=app)
                async with AsyncClient(
                    transport=transport, base_url="http://test"
                ) as client:
                    response = await client.get("/")

                    assert response.status_code == 200
                    data = response.json()
                    assert data["name"] == "Tamil Nadu News Bot"
                    assert data["version"] == "1.0.0"
                    assert data["status"] == "running"


@pytest.mark.asyncio
async def test_get_latest_news(mock_settings, sample_articles):
    with patch("app.main.create_tables", new_callable=AsyncMock):
        with patch("app.main.start_scheduler"):
            with patch("app.main.stop_scheduler"):
                with patch(
                    "app.api.routes.news.news_service.fetch_tamilnadu_news",
                    new_callable=AsyncMock,
                ) as mock_fetch:
                    mock_fetch.return_value = sample_articles

                    from app.main import app

                    transport = ASGITransport(app=app)
                    async with AsyncClient(
                        transport=transport, base_url="http://test"
                    ) as client:
                        response = await client.get("/api/v1/news/latest")

                        assert response.status_code == 200
                        data = response.json()
                        assert data["status"] == "success"
                        assert data["total_results"] == 1


@pytest.mark.asyncio
async def test_webhook_news_command(mock_settings):
    with patch("app.main.create_tables", new_callable=AsyncMock):
        with patch("app.main.start_scheduler"):
            with patch("app.main.stop_scheduler"):
                with patch(
                    "app.api.routes.webhook.fetch_and_send_news", new_callable=AsyncMock
                ):
                    from app.main import app

                    transport = ASGITransport(app=app)
                    async with AsyncClient(
                        transport=transport, base_url="http://test"
                    ) as client:
                        response = await client.post(
                            "/api/v1/webhook/twilio",
                            data={
                                "From": "whatsapp:+911234567890",
                                "Body": "NEWS",
                            },
                        )

                        assert response.status_code == 200
                        data = response.json()
                        assert data["status"] == "success"


@pytest.mark.asyncio
async def test_webhook_stop_command(mock_settings):
    with patch("app.main.create_tables", new_callable=AsyncMock):
        with patch("app.main.start_scheduler"):
            with patch("app.main.stop_scheduler"):
                from app.main import app

                transport = ASGITransport(app=app)
                async with AsyncClient(
                    transport=transport, base_url="http://test"
                ) as client:
                    response = await client.post(
                        "/api/v1/webhook/twilio",
                        data={
                            "From": "whatsapp:+911234567890",
                            "Body": "STOP",
                        },
                    )

                    assert response.status_code == 200
                    data = response.json()
                    assert "unsubscribed" in data["message"].lower()


@pytest.mark.asyncio
async def test_webhook_help_command(mock_settings):
    with patch("app.main.create_tables", new_callable=AsyncMock):
        with patch("app.main.start_scheduler"):
            with patch("app.main.stop_scheduler"):
                from app.main import app

                transport = ASGITransport(app=app)
                async with AsyncClient(
                    transport=transport, base_url="http://test"
                ) as client:
                    response = await client.post(
                        "/api/v1/webhook/twilio",
                        data={
                            "From": "whatsapp:+911234567890",
                            "Body": "HELP",
                        },
                    )

                    assert response.status_code == 200
                    data = response.json()
                    assert "commands" in data["message"].lower()
