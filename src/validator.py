from datetime import datetime
from decimal import Decimal, InvalidOperation
try:
    from .schemas import ExtractedRecord
except ImportError:
    from schemas import ExtractedRecord

CONFIDENCE_THRESHOLD = 0.85

def validate_invoice(record: dict) -> list[str]:
    """Validate a raw invoice record before staging."""
    errors = []
    amounts = {}

    for field_name in ("subtotal", "tax", "total"):
        value = record.get(field_name)
        try:
            amount = Decimal(str(value))
            if not amount.is_finite():
                raise InvalidOperation
        except (InvalidOperation, TypeError, ValueError):
            errors.append(f"Invalid {field_name} amount")
            continue
        amounts[field_name] = amount
        if amount < 0:
            errors.append("Amounts must not be negative")

    if len(amounts) == 3 and all(amount >= 0 for amount in amounts.values()):
        if abs(amounts["subtotal"] + amounts["tax"] - amounts["total"]) > Decimal("0.01"):
            errors.append("Total must equal subtotal plus tax (within $0.01)")

    invoice_date = record.get("invoice_date")
    try:
        date_text = str(invoice_date)
        parsed_date = datetime.strptime(date_text, "%Y-%m-%d")
        if parsed_date.strftime("%Y-%m-%d") != date_text:
            raise ValueError
    except (TypeError, ValueError):
        errors.append("Invalid invoice date; expected YYYY-MM-DD")

    return list(dict.fromkeys(errors))

def run_quality_gates(record: ExtractedRecord, seen_hashes: set, raw_id: str) -> tuple[str, list[str]]:
    """
    Returns ('PASS' | 'REVIEW', list_of_reasons)
    """
    issues = []

    # Gate 1: Confidence check
    if record.confidence_score < CONFIDENCE_THRESHOLD or record.needs_human_review:
        issues.append(f"Low confidence ({record.confidence_score}) or flagged for review")

    # Gate 2: Valid ISO Date check
    try:
        dt = datetime.strptime(record.transaction_date, "%Y-%m-%d")
        if dt > datetime.now():
            issues.append(f"Future date detected: {record.transaction_date}")
    except ValueError:
        issues.append(f"Invalid date format: {record.transaction_date}")

    # Gate 3: Deduplication check
    dedup_key = f"{record.vendor_normalized}|{record.transaction_date}|{record.amount_usd}"
    if dedup_key in seen_hashes:
        issues.append("Duplicate transaction detected")
    else:
        seen_hashes.add(dedup_key)

    status = "REVIEW" if issues else "PASS"
    return status, issues