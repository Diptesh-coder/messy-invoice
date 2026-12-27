import pytest

from src.ingestion import parse_upload


def test_parse_csv_with_utf8_bom():
    content = b"\xef\xbb\xbfinvoice_id,invoice_date,total\nINV-1,2026-11-01,10.00\n"
    assert parse_upload("invoices.csv", content) == [
        {"invoice_id": "INV-1", "invoice_date": "2026-11-01", "total": "10.00"}
    ]


def test_parse_json_records_wrapper():
    content = b'{"records":[{"invoice_id":"INV-1"},{"invoice_id":"INV-2"}]}'
    assert parse_upload("invoices.json", content) == [
        {"invoice_id": "INV-1"},
        {"invoice_id": "INV-2"},
    ]


def test_reject_json_array_containing_non_objects():
    with pytest.raises(ValueError, match="Every JSON record must be an object"):
        parse_upload("invoices.json", b'[{"invoice_id":"INV-1"},3]')


def test_reject_unsupported_file_type():
    with pytest.raises(ValueError, match="Unsupported file type"):
        parse_upload("invoices.xlsx", b"")
