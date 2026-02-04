"""Sentiment analysis for financial news articles."""

from __future__ import annotations

import logging

from textblob import TextBlob

from .news_fetcher import Article

logger = logging.getLogger(__name__)

# Financial-domain keywords that shift sentiment interpretation
BULLISH_KEYWORDS = {
    "surge", "rally", "gain", "profit", "beat", "upgrade", "boom",
    "record high", "bullish", "growth", "recover", "soar", "jump",
    "outperform", "positive", "strong",
}
BEARISH_KEYWORDS = {
    "crash", "plunge", "loss", "miss", "downgrade", "slump", "decline",
    "bear", "recession", "inflation", "default", "layoff", "sell-off",
    "tumble", "weak", "negative", "fear",
}


def _keyword_bias(text: str) -> float:
    """Return a small bias based on financial keyword presence (-0.15 to +0.15)."""
    lower = text.lower()
    bull = sum(1 for kw in BULLISH_KEYWORDS if kw in lower)
    bear = sum(1 for kw in BEARISH_KEYWORDS if kw in lower)
    total = bull + bear
    if total == 0:
        return 0.0
    return round(0.15 * (bull - bear) / total, 4)


def analyze_sentiment(text: str) -> dict:
    """Analyse sentiment of a text string.

    Returns a dict with:
        polarity  – float in [-1, 1] (negative → positive)
        subjectivity – float in [0, 1] (objective → subjective)
        label     – 'positive' | 'negative' | 'neutral'
    """
    blob = TextBlob(text)
    polarity = blob.sentiment.polarity + _keyword_bias(text)
    polarity = max(-1.0, min(1.0, polarity))  # clamp
    subjectivity = blob.sentiment.subjectivity

    if polarity > 0.1:
        label = "positive"
    elif polarity < -0.1:
        label = "negative"
    else:
        label = "neutral"

    return {
        "polarity": round(polarity, 4),
        "subjectivity": round(subjectivity, 4),
        "label": label,
    }


def analyze_articles(articles: list[Article]) -> list[Article]:
    """Attach sentiment data to each article in-place and return the list."""
    for article in articles:
        text = f"{article.title}. {article.description}"
        article.sentiment = analyze_sentiment(text)
    return articles
