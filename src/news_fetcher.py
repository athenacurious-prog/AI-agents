"""Fetch financial news from multiple sources (NewsAPI, RSS feeds)."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone

import feedparser
import requests
from bs4 import BeautifulSoup

from .config import Config

logger = logging.getLogger(__name__)


@dataclass
class Article:
    """Uniform representation of a news article."""

    title: str
    description: str
    url: str
    source: str
    published_at: str
    content: str = ""
    # populated later by analysis modules
    sentiment: dict = field(default_factory=dict)
    summary: str = ""

    def short_date(self) -> str:
        """Return a human-friendly short date string."""
        try:
            dt = datetime.fromisoformat(self.published_at.replace("Z", "+00:00"))
            return dt.strftime("%Y-%m-%d %H:%M")
        except (ValueError, AttributeError):
            return self.published_at or "unknown"


class NewsFetcher:
    """Aggregate financial news from NewsAPI and RSS feeds."""

    def __init__(self, config: Config | None = None):
        self.config = config or Config()

    # ------------------------------------------------------------------
    # NewsAPI
    # ------------------------------------------------------------------

    def fetch_from_newsapi(
        self, query: str = "finance", max_results: int = 10
    ) -> list[Article]:
        """Fetch articles from NewsAPI /v2/everything endpoint."""
        if not self.config.NEWS_API_KEY:
            logger.warning("NEWS_API_KEY not configured — skipping NewsAPI.")
            return []

        url = f"{self.config.NEWS_API_BASE_URL}/everything"
        params = {
            "q": query,
            "language": "en",
            "sortBy": "publishedAt",
            "pageSize": min(max_results, 100),
            "apiKey": self.config.NEWS_API_KEY,
        }

        try:
            resp = requests.get(url, params=params, timeout=15)
            resp.raise_for_status()
            data = resp.json()
        except requests.RequestException as exc:
            logger.error("NewsAPI request failed: %s", exc)
            return []

        articles: list[Article] = []
        for item in data.get("articles", []):
            articles.append(
                Article(
                    title=item.get("title", ""),
                    description=item.get("description", "") or "",
                    url=item.get("url", ""),
                    source=item.get("source", {}).get("name", "NewsAPI"),
                    published_at=item.get("publishedAt", ""),
                    content=item.get("content", "") or "",
                )
            )
        return articles

    # ------------------------------------------------------------------
    # RSS Feeds
    # ------------------------------------------------------------------

    def fetch_from_rss(self, max_per_feed: int = 5) -> list[Article]:
        """Fetch articles from pre-configured RSS feeds."""
        articles: list[Article] = []
        for feed_url in self.config.RSS_FEEDS:
            try:
                feed = feedparser.parse(feed_url)
                source_name = feed.feed.get("title", feed_url)
                for entry in feed.entries[:max_per_feed]:
                    published = entry.get("published", "")
                    description = entry.get("summary", "")
                    # Strip HTML tags from description
                    if description:
                        description = BeautifulSoup(
                            description, "html.parser"
                        ).get_text(separator=" ", strip=True)
                    articles.append(
                        Article(
                            title=entry.get("title", ""),
                            description=description,
                            url=entry.get("link", ""),
                            source=source_name,
                            published_at=published,
                        )
                    )
            except Exception as exc:
                logger.error("Failed to parse RSS feed %s: %s", feed_url, exc)
        return articles

    # ------------------------------------------------------------------
    # Combined fetch
    # ------------------------------------------------------------------

    def fetch_all(
        self,
        query: str = "finance",
        max_api_results: int = 10,
        max_rss_per_feed: int = 5,
    ) -> list[Article]:
        """Fetch from all configured sources and return a merged list."""
        articles: list[Article] = []
        articles.extend(self.fetch_from_newsapi(query, max_api_results))
        articles.extend(self.fetch_from_rss(max_rss_per_feed))

        # Deduplicate by URL
        seen_urls: set[str] = set()
        unique: list[Article] = []
        for a in articles:
            if a.url and a.url not in seen_urls:
                seen_urls.add(a.url)
                unique.append(a)
        return unique
