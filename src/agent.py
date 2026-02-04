"""Financial News AI Agent — orchestrates fetching, analysis, and reporting."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field

from .config import Config
from .news_fetcher import Article, NewsFetcher
from .sentiment_analyzer import analyze_articles
from .summarizer import summarize_articles

logger = logging.getLogger(__name__)


@dataclass
class AgentReport:
    """Final output produced by the agent."""

    query: str
    total_articles: int
    articles: list[Article] = field(default_factory=list)
    market_sentiment: dict = field(default_factory=dict)

    def overall_label(self) -> str:
        avg = self.market_sentiment.get("average_polarity", 0)
        if avg > 0.1:
            return "Bullish"
        elif avg < -0.1:
            return "Bearish"
        return "Neutral"


class FinancialNewsAgent:
    """High-level agent that ties all modules together.

    Usage::

        agent = FinancialNewsAgent()
        report = agent.run("tech stocks earnings")
    """

    def __init__(self, config: Config | None = None):
        self.config = config or Config()
        self.fetcher = NewsFetcher(self.config)

    def run(
        self,
        query: str | None = None,
        max_articles: int | None = None,
        skip_summary: bool = False,
    ) -> AgentReport:
        """Execute the full pipeline and return an AgentReport."""
        query = query or self.config.DEFAULT_QUERY
        max_articles = max_articles or self.config.MAX_ARTICLES

        logger.info("Fetching news for query: %s", query)
        articles = self.fetcher.fetch_all(query=query, max_api_results=max_articles)

        if not articles:
            logger.warning("No articles found for query: %s", query)
            return AgentReport(query=query, total_articles=0)

        # Cap to requested maximum
        articles = articles[:max_articles]

        logger.info("Analysing sentiment for %d articles …", len(articles))
        analyze_articles(articles)

        if not skip_summary:
            logger.info("Generating summaries …")
            summarize_articles(articles, self.config)

        # Compute aggregate sentiment
        polarities = [a.sentiment.get("polarity", 0) for a in articles]
        avg_polarity = sum(polarities) / len(polarities) if polarities else 0
        sentiment_counts = {"positive": 0, "negative": 0, "neutral": 0}
        for a in articles:
            label = a.sentiment.get("label", "neutral")
            sentiment_counts[label] += 1

        market_sentiment = {
            "average_polarity": round(avg_polarity, 4),
            "distribution": sentiment_counts,
        }

        return AgentReport(
            query=query,
            total_articles=len(articles),
            articles=articles,
            market_sentiment=market_sentiment,
        )
