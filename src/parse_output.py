"""Parse and expand LLM JSON outputs into structured records.

Defines the output schema and handles missing/malformed fields gracefully.
"""
from typing import Any

# Canonical output schema — every record will have these fields
OUTPUT_SCHEMA = {
    "summary": "",
    "sentiment": "",
    "sentiment_score": 0.0,
    "emotions": [],
    "primary_topic": "",
    "all_topics": [],
    "root_cause_labels": [],
    "root_cause_category": [],
    "root_cause_details": "",
    "quality_score": 0,
    "agent_actions": [],
    "resolution_status": "",
    "resolution_summary": "",
    "self_service_indicator": "",
    "self_service_markers": [],
    "complaint_category": "",
    "churn_risk": "",
    "churn_reason": "",
    "keywords": [],
}

# Fields that default to [] when missing
LIST_FIELDS = {
    "emotions", "all_topics", "root_cause_labels", "root_cause_category",
    "agent_actions", "self_service_markers", "keywords",
}


def _normalize_key(key: str) -> str:
    """Normalize LLM output keys to snake_case."""
    return key.lower().replace(" ", "_").replace("-", "_")


def _default_value(field: str) -> Any:
    return [] if field in LIST_FIELDS else OUTPUT_SCHEMA.get(field, "")


def parse_single(result: dict | None) -> dict[str, Any]:
    """Parse a single LLM result into the canonical schema."""
    parsed = {}
    if not result:
        return {k: _default_value(k) for k in OUTPUT_SCHEMA}

    # Map LLM output keys to schema keys
    normalized = {_normalize_key(k): v for k, v in result.items()}
    for field in OUTPUT_SCHEMA:
        val = normalized.get(field)
        if val is None:
            val = _default_value(field)
        parsed[field] = val
    return parsed


def expand_results(records: list[dict], results: list[dict | None]) -> list[dict]:
    """Expand LLM results into the original records."""
    enriched = []
    for record, result in zip(records, results):
        parsed = parse_single(result)
        merged = {**record, **parsed}
        merged.pop("_processed_text", None)
        enriched.append(merged)
    return enriched
