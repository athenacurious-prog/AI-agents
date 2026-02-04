# Financial News AI Agent

An AI-powered agent that fetches financial news from multiple sources, performs sentiment analysis, and generates concise summaries with market insights.

## Features

- **Multi-source news fetching** — NewsAPI and RSS feeds (Yahoo Finance, CNBC, MarketWatch)
- **Sentiment analysis** — TextBlob NLP with financial-domain keyword boosting
- **LLM summarization** — OpenAI or Anthropic models, with extractive fallback
- **Rich CLI output** — colour-coded sentiment table and article summaries

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Configure API keys
cp .env.example .env
# Edit .env with your keys

# 3. Run the agent
python main.py "tech stocks"
```

## Usage

```
python main.py [query] [-n MAX_ARTICLES] [--no-summary] [-v]
```

| Flag | Description |
|------|-------------|
| `query` | Search term (default: `stock market`) |
| `-n, --max-articles` | Max articles to process (default: 10) |
| `--no-summary` | Skip LLM summarization |
| `-v, --verbose` | Enable debug logging |

### Examples

```bash
# Search for bitcoin news, limit to 5 articles
python main.py "bitcoin" -n 5

# Quick sentiment scan without summaries
python main.py "earnings report" --no-summary

# Verbose mode for debugging
python main.py "S&P 500" -v
```

## Project Structure

```
├── main.py                  # CLI entry point
├── src/
│   ├── __init__.py
│   ├── agent.py             # Agent orchestrator
│   ├── config.py            # Configuration management
│   ├── news_fetcher.py      # Multi-source news fetching
│   ├── sentiment_analyzer.py # Sentiment analysis
│   └── summarizer.py        # LLM-powered summarization
├── .env.example             # Environment variable template
├── requirements.txt         # Python dependencies
└── README.md
```

## Configuration

Copy `.env.example` to `.env` and set your API keys:

| Variable | Required | Description |
|----------|----------|-------------|
| `NEWS_API_KEY` | Recommended | [NewsAPI](https://newsapi.org) key for fetching articles |
| `OPENAI_API_KEY` | Optional | OpenAI key for GPT summarization |
| `ANTHROPIC_API_KEY` | Optional | Anthropic key for Claude summarization |
| `LLM_PROVIDER` | Optional | `openai` (default) or `anthropic` |

The agent works without any API keys — it will fall back to RSS feeds for news and extractive summarization.

## Architecture

```
Query → NewsFetcher (NewsAPI + RSS) → SentimentAnalyzer → Summarizer → Report
```

1. **NewsFetcher** pulls articles from NewsAPI and RSS feeds, deduplicates by URL
2. **SentimentAnalyzer** scores each article using TextBlob + financial keyword boosting
3. **Summarizer** generates concise summaries via LLM (or extractive fallback)
4. **Agent** orchestrates the pipeline and computes aggregate market sentiment
