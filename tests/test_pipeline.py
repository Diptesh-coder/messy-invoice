from src.pipeline import process_records


def test_process_records_routes_valid_and_invalid_invoices():
    records = [
        {
            "invoice_id": "INV-1",
            "subtotal": "100",
            "tax": "10",
            "total": "110",
            "invoice_date": "2026-12-27",
        },
        {
            "invoice_id": "INV-2",
            "subtotal": "100",
            "tax": "10",
            "total": "115",
            "invoice_date": "2026-12-27",
        },
    ]

    results = process_records(records)

    assert [row["status"] for row in results] == ["Staged", "Review"]
    assert results[0]["validation_errors"] == []
    assert "Total must equal subtotal plus tax (within $0.01)" in results[1]["validation_errors"]
    assert records[0].get("status") is None
