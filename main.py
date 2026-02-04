#!/usr/bin/env python3
"""CLI entry-point for the Financial News AI Agent."""

from __future__ import annotations

import argparse
import logging
import sys

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from src.agent import FinancialNewsAgent
from src.config import Config

console = Console()


def _sentiment_color(label: str) -> str:
    return {"positive": "green", "negative": "red", "neutral": "yellow"}.get(
        label, "white"
    )


def display_report(report) -> None:
    """Pretty-print an AgentReport to the terminal."""
    # Header
    overall = report.overall_label()
    color = {"Bullish": "green", "Bearish": "red", "Neutral": "yellow"}.get(
        overall, "white"
    )
    header = Text.assemble(
        ("Financial News Report", "bold"),
        " — query: ",
        (report.query, "cyan"),
        " | articles: ",
        (str(report.total_articles), "cyan"),
        " | market mood: ",
        (overall, f"bold {color}"),
    )
    console.print(Panel(header, expand=False))

    if not report.articles:
        console.print("[yellow]No articles found. Try a different query.[/yellow]")
        return

    # Sentiment distribution
    dist = report.market_sentiment.get("distribution", {})
    dist_text = (
        f"[green]+{dist.get('positive', 0)}[/green]  "
        f"[yellow]~{dist.get('neutral', 0)}[/yellow]  "
        f"[red]-{dist.get('negative', 0)}[/red]  "
        f"avg polarity: {report.market_sentiment.get('average_polarity', 0):.4f}"
    )
    console.print(f"\nSentiment overview: {dist_text}\n")

    # Articles table
    table = Table(show_lines=True, expand=True)
    table.add_column("#", width=3, justify="right")
    table.add_column("Title", ratio=3)
    table.add_column("Source", ratio=1)
    table.add_column("Sentiment", width=10, justify="center")
    table.add_column("Polarity", width=8, justify="center")
    table.add_column("Date", width=16)

    for idx, article in enumerate(report.articles, 1):
        label = article.sentiment.get("label", "neutral")
        polarity = article.sentiment.get("polarity", 0)
        table.add_row(
            str(idx),
            article.title,
            article.source,
            f"[{_sentiment_color(label)}]{label}[/{_sentiment_color(label)}]",
            f"{polarity:+.2f}",
            article.short_date(),
        )

    console.print(table)

    # Summaries
    console.print("\n[bold]Article Summaries[/bold]\n")
    for idx, article in enumerate(report.articles, 1):
        if article.summary:
            console.print(
                Panel(
                    article.summary,
                    title=f"[bold]{idx}. {article.title[:80]}[/bold]",
                    border_style="dim",
                    expand=False,
                )
            )


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Financial News AI Agent — fetch, analyse, and summarise market news."
    )
    parser.add_argument(
        "query",
        nargs="?",
        default=None,
        help="Search query (e.g. 'tech stocks', 'bitcoin', 'earnings'). "
        "Defaults to 'stock market'.",
    )
    parser.add_argument(
        "-n",
        "--max-articles",
        type=int,
        default=None,
        help="Maximum number of articles to process (default: 10).",
    )
    parser.add_argument(
        "--no-summary",
        action="store_true",
        help="Skip LLM-based summarization (faster, no API key needed).",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Enable verbose / debug logging.",
    )
    args = parser.parse_args(argv)

    # Logging
    log_level = logging.DEBUG if args.verbose else logging.WARNING
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    # Config warnings
    for warning in Config.validate():
        console.print(f"[yellow]Warning:[/yellow] {warning}")

    agent = FinancialNewsAgent()
    with console.status("[bold cyan]Fetching & analysing financial news …[/bold cyan]"):
        report = agent.run(
            query=args.query,
            max_articles=args.max_articles,
            skip_summary=args.no_summary,
        )

    display_report(report)


if __name__ == "__main__":
    main()
