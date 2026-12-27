"""Main ETL pipeline orchestration entry point."""
from pathlib import Path
import json
from collections.abc import Iterable, Mapping
from typing import Any
try:
    from .validator import validate_invoice
except ImportError:
    from validator import validate_invoice

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
STAGING = ROOT / "data" / "staging"
REVIEW = ROOT / "data" / "review_queue"
LOG = ROOT / "logs" / "audit_log.jsonl"

def process_records(records: Iterable[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """Validate invoice records and return rows labeled for staging or review."""
    results = []
    for record in records:
        row = dict(record)
        errors = validate_invoice(row)
        row["status"] = "Review" if errors else "Staged"
        row["validation_errors"] = errors
        results.append(row)
    return results

def process_record(record: dict) -> dict:
    errors = validate_invoice(record)
    if errors:
        destination = REVIEW / "failed_records.jsonl"
        status = "review"
    else:
        destination = STAGING / "validated_records.jsonl"
        status = "staged"
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, default=str) + "\n")
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"status": status, "errors": errors, "record": record}, default=str) + "\n")
    return {"status": status, "errors": errors}

if __name__ == "__main__":
    print("ETL scaffold ready. Add source-file ingestion and extractor integration.")
