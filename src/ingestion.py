"""Input parsing for uploaded invoice CSV and JSON files."""
import csv
import io
import json
from collections.abc import Mapping
from typing import Any


def parse_upload(filename: str, content: bytes) -> list[dict[str, Any]]:
    """Parse a CSV or JSON upload into invoice records."""
    extension = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValueError("File must be encoded as UTF-8.") from exc

    if extension == "csv":
        records = _parse_csv(text)
    elif extension == "json":
        records = _parse_json(text)
    else:
        raise ValueError("Unsupported file type. Upload a .csv or .json file.")

    if not records:
        raise ValueError("The uploaded file contains no records.")
    if not all(isinstance(record, Mapping) for record in records):
        raise ValueError("Every JSON record must be an object.")
    return [dict(record) for record in records]


def _parse_csv(text: str) -> list[dict[str, Any]]:
    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames or any(not name.strip() for name in reader.fieldnames):
        raise ValueError("CSV must include a header row with named columns.")
    if len(set(reader.fieldnames)) != len(reader.fieldnames):
        raise ValueError("CSV column names must be unique.")
    records = list(reader)
    if any(None in record for record in records):
        raise ValueError("CSV rows must not contain more values than the header.")
    return records


def _parse_json(text: str) -> list[Any]:
    try:
        payload = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON: {exc.msg}") from exc

    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict) and isinstance(payload.get("records"), list):
        return payload["records"]
    if isinstance(payload, dict):
        return [payload]
    raise ValueError("JSON must be an object, an array of objects, or an object with a 'records' array.")
