"""Main pipeline orchestrator: preprocess → LLM batch → parse → export.

Executes LLM calls concurrently via ThreadPoolExecutor with configurable workers.
"""
from __future__ import annotations

import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

from .config import MAX_WORKERS, OUTPUT_DIR
from .preprocess import preprocess, load_lexicons
from .llm_job import render_cached_prefix, analyze_text
from .parse_output import expand_results, OUTPUT_SCHEMA
from .usage_logger import UsageLogger


def load_taxonomy(config_dir: str = "config") -> dict:
    """Load topic and root cause taxonomies from config."""
    import yaml
    config_path = Path(config_dir)
    taxonomy = {}
    topics_file = config_path / "topics.yaml"
    if topics_file.exists():
        taxonomy["topics"] = yaml.safe_load(topics_file.read_text()) or {}
    root_causes_file = config_path / "root_causes.yaml"
    if root_causes_file.exists():
        taxonomy["root_causes"] = yaml.safe_load(root_causes_file.read_text()) or {}
    return taxonomy


def run_pipeline(
    records: list[dict[str, Any]],
    text_field: str = "text",
    config_dir: str = "config",
    output_dir: str | None = None,
    model: str | None = None,
    max_workers: int | None = None,
) -> list[dict[str, Any]]:
    """Run the full NLP pipeline on a batch of records.

    Args:
        records: List of dicts, each containing at minimum a text field.
        text_field: Key for the text to analyze.
        config_dir: Path to config directory with taxonomies and lexicons.
        output_dir: Where to write results.
        model: LLM model override.
        max_workers: Concurrency override.

    Returns:
        List of enriched records with LLM-extracted fields.
    """
    output_dir = output_dir or OUTPUT_DIR
    max_workers = max_workers or MAX_WORKERS

    # 1. Load config
    lexicons = load_lexicons(f"{config_dir}/lexicons.yaml")
    taxonomy = load_taxonomy(config_dir)
    topics_str = "\n".join(f"- {t}" for t in taxonomy.get("topics", {}).get("items", []))
    root_causes_str = "\n".join(f"- {r}" for r in taxonomy.get("root_causes", {}).get("items", []))

    # 2. Preprocess
    for record in records:
        record["_processed_text"] = preprocess(record.get(text_field, ""), lexicons)

    # 3. Build cached prefix
    cached_prefix = render_cached_prefix(
        taxonomy_topics=topics_str,
        taxonomy_root_causes=root_causes_str,
    )

    # 4. LLM batch processing
    logger = UsageLogger()
    results: list[dict | None] = [None] * len(records)

    def process_row(i: int, record: dict) -> tuple[int, dict | None]:
        profile = json.dumps({
            k: v for k, v in record.items()
            if k not in (text_field, "_processed_text") and v
        }, default=str)
        out = analyze_text(
            text=record["_processed_text"],
            customer_profile=profile,
            cached_prefix=cached_prefix,
            model=model,
        )
        return i, out

    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        futures = [pool.submit(process_row, i, r) for i, r in enumerate(records)]
        for future in as_completed(futures):
            i, out = future.result()
            results[i] = out
            logger.add(row_index=i, success=out is not None)

    # 5. Expand results
    enriched = expand_results(records, results)

    # 6. Export
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    output_path = Path(output_dir) / "results.json"
    with open(output_path, "w") as f:
        json.dump(enriched, f, indent=2, default=str)

    logger.write_summary(output_dir)
    return enriched
