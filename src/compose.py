"""Compose the daily newsletter from FeedItems.

Pipeline:
  1. Rank items by source priority + recency
  2. Take top N
  3. Qwen-summarize each
  4. Render with Jinja2 template
  5. Insert sponsorship slot if configured

Output: HTML body + plaintext body, ready to push to Beehiiv/Substack.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from jinja2 import Environment, FileSystemLoader, StrictUndefined

from . import fetch as fetch_mod
from . import qwen_client


@dataclass
class NewsletterConfig:
    name: str
    tagline: str
    style: str                                  # passed to Qwen
    feeds: list[dict[str, str]]                 # [{"url": "...", "name": "..."}]
    items_per_issue: int = 8
    hours_window: int = 24
    sponsorship_html: str | None = None
    template_dir: Path | None = None


def compose(config: NewsletterConfig) -> dict[str, str]:
    """Returns {'html': ..., 'plaintext': ..., 'subject': ...}"""
    all_items: list[fetch_mod.FeedItem] = []
    for feed in config.feeds:
        all_items.extend(fetch_mod.fetch_feed(feed["url"], source_name=feed.get("name", "")))

    items = fetch_mod.dedupe(all_items)
    items = fetch_mod.filter_recent(items, hours=config.hours_window)
    items.sort(key=lambda i: i.published_at, reverse=True)
    items = items[:config.items_per_issue]

    blurbs = []
    for item in items:
        body = item.summary or item.title
        blurb = qwen_client.summarize(text=body, style=config.style)
        blurbs.append({
            "title": item.title,
            "link": item.link,
            "source": item.source,
            "blurb": blurb,
            "date": item.published_at.strftime("%Y-%m-%d"),
        })

    template_dir = config.template_dir or Path(__file__).parent / "templates"
    env = Environment(loader=FileSystemLoader(str(template_dir)), undefined=StrictUndefined)

    html = env.get_template("issue.html.j2").render(config=config, items=blurbs)
    plain = env.get_template("issue.txt.j2").render(config=config, items=blurbs)

    subject = blurbs[0]["title"] if blurbs else f"{config.name} — daily issue"
    if len(subject) > 70:
        subject = subject[:67] + "..."

    return {"html": html, "plaintext": plain, "subject": subject}
