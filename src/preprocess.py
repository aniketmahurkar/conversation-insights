"""Text preprocessing for LLM analysis.

Deterministic cleanup: HTML removal, emoji conversion, whitespace normalization.
Does NOT infer labels — purely a text cleanup step.
"""
import re
from pathlib import Path
import yaml


def load_lexicons(config_path: str = "config/lexicons.yaml") -> dict:
    """Load phrase replacements and chat word normalizations."""
    path = Path(config_path)
    if not path.exists():
        return {"phrases": {}, "chat_words": {}, "emoticons": {}}
    return yaml.safe_load(path.read_text()) or {}


def replace_phrases(text: str, phrase_map: dict) -> str:
    """Replace multi-word phrases (longest first to avoid partial matches)."""
    for k in sorted(phrase_map.keys(), key=len, reverse=True):
        text = re.sub(re.escape(k), phrase_map[k], text, flags=re.IGNORECASE)
    return text


def normalize_chat_words(text: str, chat_map: dict) -> str:
    """Normalize informal chat abbreviations to standard English."""
    def repl(m):
        return chat_map.get(m.group(0).lower(), m.group(0))
    return re.sub(r"\b[a-zA-Z][a-zA-Z']*\b", repl, text)


def strip_html(text: str) -> str:
    """Remove HTML tags."""
    return re.sub(r"<[^>]+>", " ", text)


def convert_emojis(text: str) -> str:
    """Convert unicode emoji to text description."""
    try:
        import emoji
        text = emoji.demojize(text)
        text = re.sub(r":([a-z_]+):", r" \1 ", text)
    except ImportError:
        pass
    return text


def preprocess(text: str, lexicons: dict | None = None) -> str:
    """Full preprocessing pipeline for a single text input."""
    if not isinstance(text, str) or not text.strip():
        return ""

    text = strip_html(text)
    text = convert_emojis(text)

    if lexicons:
        text = replace_phrases(text, lexicons.get("phrases", {}))
        text = normalize_chat_words(text, lexicons.get("chat_words", {}))

    # Whitespace cleanup
    text = re.sub(r"\s+", " ", text).strip()
    return text
