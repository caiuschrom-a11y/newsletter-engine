"""Local Qwen client (LM Studio)."""

from __future__ import annotations

from openai import OpenAI
from tenacity import retry, stop_after_attempt, wait_exponential

DEFAULT_BASE_URL = "http://localhost:11434/v1"
DEFAULT_MODEL = "qwen3-30b"


def make_client(*, base_url: str = DEFAULT_BASE_URL, api_key: str = "lm-studio") -> OpenAI:
    return OpenAI(base_url=base_url, api_key=api_key)


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=4))
def summarize(*, text: str, style: str, max_tokens: int = 250, client: OpenAI | None = None) -> str:
    c = client or make_client()
    resp = c.chat.completions.create(
        model=DEFAULT_MODEL,
        messages=[
            {"role": "system", "content": f"You write newsletter blurbs in this style: {style}"},
            {"role": "user", "content": f"Summarize this article in 60-100 words for a newsletter blurb:\n\n{text}"},
        ],
        max_tokens=max_tokens,
        temperature=0.5,
    )
    return (resp.choices[0].message.content or "").strip()
