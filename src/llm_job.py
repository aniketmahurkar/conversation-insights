"""LLM inference with cached prefix + per-row suffix pattern.

Architecture:
- Static prefix (system prompt + taxonomy + product context) cached once per batch
- Per-row suffix (customer profile + transcript) sent individually
- Structured JSON output enforced via response format
- Retry with exponential backoff
"""
import json
import re
import time
from pathlib import Path
from string import Template
from typing import Any

from .config import LLM_MODEL, LLM_TEMPERATURE, MAX_RETRIES

try:
    import litellm
    HAS_LLM = True
except ImportError:
    HAS_LLM = False


def load_prompt(path: str, **kwargs) -> str:
    """Load a prompt template and substitute placeholders."""
    resolved = Path(__file__).parent / path
    if not resolved.exists():
        resolved = Path(path)
    template_str = resolved.read_text(encoding="utf-8")
    return Template(template_str).safe_substitute(**kwargs)


def clean_json_fences(raw: str) -> str:
    """Strip markdown code fences from LLM JSON output."""
    raw = raw.strip()
    raw = re.sub(r"^```(?:json)?\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)
    return raw.strip()


def render_cached_prefix(
    taxonomy_topics: str,
    taxonomy_root_causes: str,
    product_context: str = "",
) -> str:
    """Render the static prefix prompt with taxonomy injection."""
    return load_prompt(
        "prompts/analysis_prefix.md",
        taxonomy_topics=taxonomy_topics,
        taxonomy_root_causes=taxonomy_root_causes,
        product_context=product_context,
    )


def analyze_text(
    text: str,
    customer_profile: str,
    cached_prefix: str,
    model: str | None = None,
    temperature: float | None = None,
) -> dict[str, Any] | None:
    """Analyze a single text input. Returns structured JSON dict or None on failure."""
    if not HAS_LLM:
        return None

    model = model or LLM_MODEL
    temperature = temperature if temperature is not None else LLM_TEMPERATURE

    suffix = load_prompt(
        "prompts/analysis_suffix.md",
        customer_profile=customer_profile,
        transcript=text,
    )

    messages = [
        {"role": "system", "content": cached_prefix},
        {"role": "user", "content": suffix},
    ]

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            resp = litellm.completion(
                model=model,
                messages=messages,
                temperature=temperature,
                response_format={"type": "json_object"},
            )
            raw = resp.choices[0].message.content or ""
            raw = clean_json_fences(raw)
            return json.loads(raw)
        except Exception:
            time.sleep(1.5 ** attempt)

    return None
