"""LLM usage logging — tracks tokens, costs, success rates per batch run."""
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class UsageLogger:
    """Accumulates per-row usage stats and writes batch summary."""

    def __init__(self, model_id: str = ""):
        self.model_id = model_id
        self.rows: list[dict[str, Any]] = []
        self.start_time = datetime.now(timezone.utc)

    def add(self, row_index: int, success: bool, tokens: dict | None = None):
        entry = {
            "row_index": row_index,
            "success": success,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        if tokens:
            entry.update(tokens)
        self.rows.append(entry)

    def write_summary(self, output_dir: str):
        """Write usage summary to output directory."""
        path = Path(output_dir)
        path.mkdir(parents=True, exist_ok=True)

        total = len(self.rows)
        successes = sum(1 for r in self.rows if r["success"])
        elapsed = (datetime.now(timezone.utc) - self.start_time).total_seconds()

        summary = {
            "model_id": self.model_id,
            "timestamp": self.start_time.isoformat(),
            "total_rows": total,
            "successful": successes,
            "failed": total - successes,
            "success_rate": successes / total if total > 0 else 0,
            "elapsed_seconds": round(elapsed, 1),
            "rows_per_second": round(total / elapsed, 2) if elapsed > 0 else 0,
        }

        summary_path = path / "usage_summary.json"
        with open(summary_path, "w") as f:
            json.dump(summary, f, indent=2)

        # Detailed log
        log_path = path / "usage_log.jsonl"
        with open(log_path, "w") as f:
            for row in self.rows:
                f.write(json.dumps(row) + "\n")
