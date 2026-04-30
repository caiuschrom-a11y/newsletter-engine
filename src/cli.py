"""Newsletter engine CLI."""

from __future__ import annotations

from pathlib import Path

import click
import yaml

from . import compose as compose_mod
from . import publish


@click.group()
def cli() -> None:
    """RSS → Qwen → newsletter."""


@cli.command()
@click.argument("config_yaml", type=click.Path(exists=True, path_type=Path))
@click.option("--out", type=click.Path(path_type=Path), default=Path("issue.md"))
def build(config_yaml: Path, out: Path) -> None:
    """Compose a newsletter issue and write to a Markdown file."""
    cfg = _load(config_yaml)
    issue = compose_mod.compose(cfg)
    publish.export_markdown(html=issue["html"], plaintext=issue["plaintext"], subject=issue["subject"], out=out)
    click.echo(f"wrote {out}  subject={issue['subject']!r}")


@cli.command()
@click.argument("config_yaml", type=click.Path(exists=True, path_type=Path))
@click.option("--publication-id", required=True)
@click.option("--send", is_flag=True, help="Send instead of saving as draft")
def beehiiv(config_yaml: Path, publication_id: str, send: bool) -> None:
    """Compose + push to Beehiiv (draft by default; --send to mail it)."""
    cfg = _load(config_yaml)
    issue = compose_mod.compose(cfg)
    res = publish.publish_to_beehiiv(
        publication_id=publication_id, html=issue["html"], subject=issue["subject"], send=send,
    )
    click.echo(f"beehiiv response: {res.get('data', {}).get('id', res)}")


def _load(path: Path) -> compose_mod.NewsletterConfig:
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    return compose_mod.NewsletterConfig(
        name=raw["name"],
        tagline=raw.get("tagline", ""),
        style=raw.get("style", "neutral, terse, factual"),
        feeds=raw["feeds"],
        items_per_issue=int(raw.get("items_per_issue", 8)),
        hours_window=int(raw.get("hours_window", 24)),
        sponsorship_html=raw.get("sponsorship_html"),
    )


if __name__ == "__main__":
    cli()
