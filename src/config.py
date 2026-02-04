"""Configuration management for the Financial News AI Agent."""

import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Central configuration loaded from environment variables."""

    NEWS_API_KEY: str = os.getenv("NEWS_API_KEY", "")
    NEWS_API_BASE_URL: str = "https://newsapi.org/v2"

    # RSS feed URLs for financial news
    RSS_FEEDS: list[str] = [
        "https://feeds.finance.yahoo.com/rss/2.0/headline?s=^GSPC&region=US&lang=en-US",
        "https://www.cnbc.com/id/100003114/device/rss/rss.html",
        "https://feeds.marketwatch.com/marketwatch/topstories/",
    ]

    # LLM settings
    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "openai")
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")
    ANTHROPIC_MODEL: str = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-20250514")

    # Agent defaults
    DEFAULT_QUERY: str = "stock market"
    MAX_ARTICLES: int = 10

    @classmethod
    def validate(cls) -> list[str]:
        """Return a list of configuration warnings."""
        warnings: list[str] = []
        if not cls.NEWS_API_KEY:
            warnings.append("NEWS_API_KEY is not set — NewsAPI source will be unavailable.")
        if cls.LLM_PROVIDER == "openai" and not cls.OPENAI_API_KEY:
            warnings.append("OPENAI_API_KEY is not set — LLM summarization will be unavailable.")
        if cls.LLM_PROVIDER == "anthropic" and not cls.ANTHROPIC_API_KEY:
            warnings.append("ANTHROPIC_API_KEY is not set — LLM summarization will be unavailable.")
        return warnings
