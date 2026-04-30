"""RSS feed fetcher + dedup + recency filter."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any

import feedparser
from dateutil import parser as dateparser


@dataclass
class FeedItem:
    title: str
    link: str
    summary: str
    published_at: datetime
    source: str


def fetch_feed(url: str, *, source_name: str = "") -> list[FeedItem]:
    """Pull and parse one RSS/Atom feed."""
    parsed = feedparser.parse(url)
    items: list[FeedItem] = []
    src = source_name or parsed.feed.get("title", url)
    for entry in parsed.entries:
        published = _entry_dt(entry)
        if not published:
            continue
        items.append(FeedItem(
            title=entry.get("title", "(no title)"),
            link=entry.get("link", ""),
            summary=entry.get("summary", "") or entry.get("description", ""),
            published_at=published,
            source=src,
        ))
    return items


def _entry_dt(entry: Any) -> datetime | None:
    for key in ("published", "updated", "created"):
        if key in entry and entry[key]:
            try:
                dt = dateparser.parse(entry[key])
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                return dt
            except (ValueError, TypeError):
                continue
    return None


def filter_recent(items: list[FeedItem], *, hours: int = 24) -> list[FeedItem]:
    cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)
    return [i for i in items if i.published_at >= cutoff]


def dedupe(items: list[FeedItem]) -> list[FeedItem]:
    seen = set()
    out: list[FeedItem] = []
    for i in items:
        key = i.link or i.title
        if key in seen:
            continue
        seen.add(key)
        out.append(i)
    return out
