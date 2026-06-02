import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from app.models.schemas import NewsArticle
from app.services.news_service import NewsService


@pytest.fixture
def news_service():
    with patch("app.services.news_service.settings") as mock_settings:
        mock_settings.newsdata_api_key = "test_api_key"
        mock_settings.newsdata_base_url = "https://newsdata.io/api/1/news"
        mock_settings.news_country = "in"
        mock_settings.news_language = "ta,en"
        mock_settings.news_query = "Tamil Nadu"
        mock_settings.news_max_results = 5
        yield NewsService()


@pytest.fixture
def mock_news_response():
    return {
        "status": "success",
        "totalResults": 2,
        "results": [
            {
                "article_id": "article_1",
                "title": "Test News Article 1",
                "description": "This is a test description for article 1",
                "source_id": "test_source",
                "link": "https://example.com/article1",
                "pubDate": "2024-01-15T10:00:00Z",
            },
            {
                "article_id": "article_2",
                "title": "Test News Article 2",
                "description": "This is a test description for article 2",
                "source_id": "test_source",
                "link": "https://example.com/article2",
                "pubDate": "2024-01-15T11:00:00Z",
            },
        ],
    }


@pytest.mark.asyncio
async def test_fetch_from_api_success(news_service, mock_news_response):
    with patch("httpx.AsyncClient") as mock_client:
        mock_response = MagicMock()
        mock_response.json.return_value = mock_news_response
        mock_response.raise_for_status = MagicMock()

        mock_client_instance = AsyncMock()
        mock_client_instance.get.return_value = mock_response
        mock_client_instance.__aenter__.return_value = mock_client_instance
        mock_client_instance.__aexit__.return_value = None
        mock_client.return_value = mock_client_instance

        articles = await news_service._fetch_from_api()

        assert len(articles) == 2
        assert articles[0].title == "Test News Article 1"
        assert articles[1].title == "Test News Article 2"


@pytest.mark.asyncio
async def test_fetch_from_api_empty_results(news_service):
    empty_response = {"status": "success", "totalResults": 0, "results": []}

    with patch("httpx.AsyncClient") as mock_client:
        mock_response = MagicMock()
        mock_response.json.return_value = empty_response
        mock_response.raise_for_status = MagicMock()

        mock_client_instance = AsyncMock()
        mock_client_instance.get.return_value = mock_response
        mock_client_instance.__aenter__.return_value = mock_client_instance
        mock_client_instance.__aexit__.return_value = None
        mock_client.return_value = mock_client_instance

        articles = await news_service._fetch_from_api()

        assert len(articles) == 0


@pytest.mark.asyncio
async def test_filter_duplicates(news_service):
    articles = [
        NewsArticle(
            article_id="article_1",
            title="Article 1",
            description="Desc 1",
            source="source",
            url="https://example.com/1",
        ),
        NewsArticle(
            article_id="article_2",
            title="Article 2",
            description="Desc 2",
            source="source",
            url="https://example.com/2",
        ),
    ]

    mock_db = AsyncMock()
    mock_result = MagicMock()
    mock_result.fetchall.return_value = [("article_1",)]
    mock_db.execute.return_value = mock_result

    unique_articles = await news_service._filter_duplicates(mock_db, articles)

    assert len(unique_articles) == 1
    assert unique_articles[0].article_id == "article_2"


@pytest.mark.asyncio
async def test_cache_articles(news_service):
    articles = [
        NewsArticle(
            article_id="article_new",
            title="New Article",
            description="New Desc",
            source="source",
            url="https://example.com/new",
        ),
    ]

    mock_db = AsyncMock()

    await news_service._cache_articles(mock_db, articles)

    mock_db.add.assert_called_once()
    mock_db.commit.assert_called_once()
