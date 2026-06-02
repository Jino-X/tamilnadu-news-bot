from datetime import datetime
from typing import List, Optional

import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.db.database import AsyncSessionLocal
from app.db.models import NewsCache
from app.models.schemas import NewsArticle
from app.utils.logger import get_logger

logger = get_logger(__name__)


class NewsService:
    def __init__(self):
        self.api_key = settings.newsdata_api_key
        self.base_url = settings.newsdata_base_url
        self.country = settings.news_country
        self.language = settings.news_language
        self.query = settings.news_query
        self.max_results = settings.news_max_results

    async def fetch_tamilnadu_news(
        self, db: Optional[AsyncSession] = None
    ) -> List[NewsArticle]:
        should_close_db = False
        if db is None:
            db = AsyncSessionLocal()
            should_close_db = True

        try:
            articles = await self._fetch_from_api()

            if not articles:
                logger.warning("No articles fetched from NewsData.io")
                return []

            unique_articles = await self._filter_duplicates(db, articles)

            await self._cache_articles(db, unique_articles)

            return unique_articles[: self.max_results]

        except httpx.HTTPStatusError as e:
            if e.response.status_code == 429:
                logger.error("NewsData.io rate limit exceeded")
                raise Exception("News API rate limit exceeded. Please try again later.")
            logger.error(f"HTTP error fetching news: {e}")
            raise
        except httpx.RequestError as e:
            logger.error(f"Request error fetching news: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error fetching news: {e}")
            raise
        finally:
            if should_close_db:
                await db.close()

    async def _fetch_from_api(self) -> List[NewsArticle]:
        params = {
            "apikey": self.api_key,
            "q": self.query,
            "country": self.country,
            "language": self.language,
        }

        logger.info(f"Fetching news from NewsData.io with query: {self.query}")

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(self.base_url, params=params)
            response.raise_for_status()
            data = response.json()

        if data.get("status") != "success":
            logger.error(f"NewsData.io API error: {data}")
            return []

        results = data.get("results", [])
        articles = []

        for item in results:
            try:
                published_at = None
                if item.get("pubDate"):
                    try:
                        published_at = datetime.fromisoformat(
                            item["pubDate"].replace("Z", "+00:00")
                        )
                    except (ValueError, TypeError):
                        pass

                article = NewsArticle(
                    article_id=item.get("article_id", item.get("link", "")),
                    title=item.get("title", "No Title"),
                    description=item.get("description"),
                    source=item.get("source_id", "Unknown"),
                    url=item.get("link", ""),
                    published_at=published_at,
                )
                articles.append(article)
            except Exception as e:
                logger.warning(f"Error parsing article: {e}")
                continue

        logger.info(f"Fetched {len(articles)} articles from NewsData.io")
        return articles

    async def _filter_duplicates(
        self, db: AsyncSession, articles: List[NewsArticle]
    ) -> List[NewsArticle]:
        article_ids = [a.article_id for a in articles]

        result = await db.execute(
            select(NewsCache.article_id).where(NewsCache.article_id.in_(article_ids))
        )
        existing_ids = set(row[0] for row in result.fetchall())

        unique_articles = [a for a in articles if a.article_id not in existing_ids]

        logger.info(
            f"Filtered {len(articles) - len(unique_articles)} duplicate articles"
        )
        return unique_articles

    async def _cache_articles(
        self, db: AsyncSession, articles: List[NewsArticle]
    ) -> None:
        for article in articles:
            cache_entry = NewsCache(
                article_id=article.article_id,
                title=article.title,
                description=article.description,
                source=article.source,
                url=article.url,
                published_at=article.published_at,
            )
            db.add(cache_entry)

        await db.commit()
        logger.info(f"Cached {len(articles)} new articles")


news_service = NewsService()
