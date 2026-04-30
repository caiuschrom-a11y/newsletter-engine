"""Fetch tests with mocked feeds."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from src.fetch import FeedItem, dedupe, filter_recent


def _item(link: str, hours_ago: int) -> FeedItem:
    return FeedItem(
        title=f"item {link}", link=link, summary="",
        published_at=datetime.now(timezone.utc) - timedelta(hours=hours_ago),
        source="test",
    )


def test_dedupe():
    items = [_item("a", 1), _item("a", 2), _item("b", 3)]
    out = dedupe(items)
    links = [i.link for i in out]
    assert links == ["a", "b"]


def test_filter_recent_keeps_within_window():
    items = [_item("a", 5), _item("b", 30)]
    out = filter_recent(items, hours=24)
    assert [i.link for i in out] == ["a"]


def test_filter_recent_default_24h():
    items = [_item("recent", 23), _item("old", 25)]
    out = filter_recent(items)
    assert [i.link for i in out] == ["recent"]
