"""LLM-powered summarization for financial news articles."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from .config import Config

if TYPE_CHECKING:
    from .news_fetcher import Article

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = (
    "You are a concise financial news analyst. "
    "Summarize the following article in 2-3 sentences, highlighting the key "
    "market impact and any actionable insights for investors."
)


def _summarize_openai(text: str, config: Config) -> str:
    """Summarize using OpenAI models."""
    import openai

    client = openai.OpenAI(api_key=config.OPENAI_API_KEY)
    response = client.chat.completions.create(
        model=config.OPENAI_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": text},
        ],
        max_tokens=200,
        temperature=0.3,
    )
    return response.choices[0].message.content.strip()


def _summarize_anthropic(text: str, config: Config) -> str:
    """Summarize using Anthropic models."""
    import anthropic

    client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)
    response = client.messages.create(
        model=config.ANTHROPIC_MODEL,
        max_tokens=200,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": text}],
    )
    return response.content[0].text.strip()


def _fallback_summary(text: str) -> str:
    """Simple extractive fallback when no LLM key is available."""
    sentences = text.replace("\n", " ").split(". ")
    # Return first two sentences as a rough summary
    return ". ".join(sentences[:2]).strip() + ("." if not text.endswith(".") else "")


def summarize_text(text: str, config: Config | None = None) -> str:
    """Summarize a block of text using the configured LLM provider."""
    config = config or Config()
    try:
        if config.LLM_PROVIDER == "openai" and config.OPENAI_API_KEY:
            return _summarize_openai(text, config)
        if config.LLM_PROVIDER == "anthropic" and config.ANTHROPIC_API_KEY:
            return _summarize_anthropic(text, config)
    except Exception as exc:
        logger.error("LLM summarization failed: %s", exc)

    logger.info("Using extractive fallback summarizer.")
    return _fallback_summary(text)


def summarize_articles(
    articles: list[Article], config: Config | None = None
) -> list[Article]:
    """Attach a summary to each article in-place and return the list."""
    config = config or Config()
    for article in articles:
        text = f"{article.title}\n\n{article.description}"
        if article.content:
            text += f"\n\n{article.content}"
        article.summary = summarize_text(text, config)
    return articles
