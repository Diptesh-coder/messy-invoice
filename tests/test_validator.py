from src.validator import validate_invoice

def test_valid_invoice():
    record = {"subtotal": "100.00", "tax": "10.00", "total": "110.00", "invoice_date": "2026-12-27"}
    assert validate_invoice(record) == []

def test_negative_total():
    record = {"subtotal": "100", "tax": "10", "total": "-90", "invoice_date": "2026-12-27"}
    assert "Amounts must not be negative" in validate_invoice(record)

def test_bad_date():
    record = {"subtotal": "100", "tax": "10", "total": "110", "invoice_date": "27-12-2026"}
    assert "Invalid invoice date; expected YYYY-MM-DD" in validate_invoice(record)

def test_total_must_reconcile_with_subtotal_and_tax():
    record = {"subtotal": "100", "tax": "10", "total": "120", "invoice_date": "2026-12-27"}
    assert "Total must equal subtotal plus tax (within $0.01)" in validate_invoice(record)

def test_non_finite_amount_is_rejected():
    record = {"subtotal": "NaN", "tax": "10", "total": "110", "invoice_date": "2026-12-27"}
    assert "Invalid subtotal amount" in validate_invoice(record)
