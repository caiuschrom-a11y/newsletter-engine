# newsletter-engine

Programmatic niche newsletter on autopilot. RSS aggregation + Qwen
summarization + Beehiiv publishing. Designed for sponsorship-monetized
niches at 1K-100K subscribers.

## Why it makes money

- **Niche industry digests sell sponsorships at $200-$2000 per issue**
  starting at 1K subscribers. (See: Morning Brew Daily, The Hustle,
  Industry Beat, B2B Bytes.)
- **Qwen-powered = $0 marginal token cost.** Cloud Claude/GPT for
  daily news at 1K-10K subs would cost $50-500/month. Qwen local: $0.
- **Operator-as-owner** — you run it, you sell sponsorships, you keep
  100% of revenue. Or sell as a managed-service to a niche expert at
  $500-2000/mo flat.

## Niche picks (with revenue potential)

| Niche | Daily? | Sponsorship rate at 5K subs | Notes |
|-------|--------|------------------------------|-------|
| Defense procurement | weekly | $1-3K/issue | DOD contractor audience |
| Biotech IPO/funding | daily | $500-1500 | VC + bio operators |
| Ag-tech | weekly | $300-800 | Niche but well-funded sponsors |
| Niche-SaaS metrics | weekly | $400-1000 | SaaS operator audience |
| Specific-state legal | weekly | $200-600 | Bar associations as sponsor |
| Substack-economy | weekly | $300-800 | Niche but loud audience |

## Architecture

```
config.yaml (feeds + style + hours window)
     │
     ▼
fetch.py (RSS parse, dedupe, recency filter)
     │
     ▼
compose.py (rank → top N → Qwen summarize → Jinja2 render)
     │
     ▼
publish.py (Beehiiv API OR Markdown export)
```

## Run locally

```powershell
cd C:\openclaw-products\newsletter-engine
python -m venv .venv
.\.venv\Scripts\activate
pip install -e ".[dev]"

# Make sure LM Studio is running with qwen3-30b-a3b-2507

newsletter build niches/example/config.yaml --out issue.md
# or directly to Beehiiv (draft):
$env:BEEHIIV_API_KEY="..."
newsletter beehiiv niches/example/config.yaml --publication-id pub_abc
```

## Operator playbook

1. Pick a niche. (See picks above; choose one where you have a
   pre-existing audience or distribution path.)
2. Configure `config.yaml` with 5-10 high-quality RSS feeds.
3. Run a daily cron at 6am Eastern: `newsletter beehiiv config.yaml --send`.
4. Set up Beehiiv ($0 to start, scales by subscriber count).
5. Build subscriber list via:
   - Twitter/LinkedIn organic
   - Comparison-blog SEO (/blog/best-newsletters-for-X)
   - Reddit r/<niche>
   - Cross-promotion swaps
6. At 1000 subscribers, list on Sponsorship marketplaces (Sponsy,
   Paved, NewsletterStack).

Expected timeline: 4-8 months to 1K subs in a niche; sponsorship
revenue ramps from $200/issue at 1K to $1500+/issue at 5K.

## Test

```powershell
pytest tests/ -v
```
