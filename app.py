"""Streamlit interface for the invoice data quality workbench."""
import csv
import io
import json

import streamlit as st

from src.ingestion import parse_upload
from src.pipeline import process_records


SAMPLE_RECORDS = [
    {
        "invoice_id": "INV-1042",
        "vendor": "Northstar Analytics",
        "invoice_date": "2026-11-04",
        "subtotal": "1200.00",
        "tax": "96.00",
        "total": "1296.00",
    },
    {
        "invoice_id": "INV-1043",
        "vendor": "Bright Office Co.",
        "invoice_date": "2026-11-06",
        "subtotal": "245.50",
        "tax": "19.64",
        "total": "265.14",
    },
    {
        "invoice_id": "INV-1044",
        "vendor": "Westline Travel",
        "invoice_date": "2026-11-08",
        "subtotal": "830.00",
        "tax": "0.00",
        "total": "830.00",
    },
    {
        "invoice_id": "INV-1045",
        "vendor": "Unknown Supplier",
        "invoice_date": "08-11-2026",
        "subtotal": "300.00",
        "tax": "24.00",
        "total": "310.00",
    },
    {
        "invoice_id": "INV-1046",
        "vendor": "Metro Supplies",
        "invoice_date": "2026-11-12",
        "subtotal": "-42.00",
        "tax": "0.00",
        "total": "-42.00",
    },
]


def _csv_bytes(records: list[dict]) -> bytes:
    if not records:
        return b""
    output = io.StringIO(newline="")
    columns = list(dict.fromkeys(key for record in records for key in record))
    writer = csv.DictWriter(output, fieldnames=columns, extrasaction="ignore")
    writer.writeheader()
    for record in records:
        writer.writerow({
            key: "; ".join(value) if isinstance(value, list) else value
            for key, value in record.items()
        })
    return output.getvalue().encode("utf-8")


st.set_page_config(
    page_title="LedgerLens | Invoice Quality",
    page_icon="🧾",
    layout="wide",
)

st.markdown(
    """
    <style>
    .stApp { background: #f5f7fb; }
    .block-container { max-width: 1180px; padding-top: 2rem; }
    [data-testid="stMetric"] {
        background: #ffffff; padding: 1rem 1.15rem; border: 1px solid #e6eaf1;
        border-radius: 12px;
    }
    .eyebrow { color: #53647b; font-size: .82rem; letter-spacing: .12em;
        text-transform: uppercase; font-weight: 700; }
    </style>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown("## 🧾 LedgerLens")
    st.caption("Invoice data quality workbench")
    source = st.radio("Choose input", ["Explore sample data", "Upload a file"])
    uploaded_file = None
    if source == "Upload a file":
        uploaded_file = st.file_uploader(
            "Invoice records",
            type=["csv", "json"],
            help="CSV with headers or JSON object/array. Maximum 10 MB.",
        )
        if uploaded_file and uploaded_file.size > 10 * 1024 * 1024:
            st.error("File exceeds the 10 MB upload limit.")
            uploaded_file = None

st.markdown('<div class="eyebrow">Data operations · Invoice ETL</div>', unsafe_allow_html=True)
st.title("Turn messy invoices into trusted data.")
st.write(
    "Upload a CSV or JSON file to validate invoice amounts and dates, "
    "route exceptions for review, and export the results."
)

records = None
if source == "Explore sample data":
    records = SAMPLE_RECORDS
elif uploaded_file is not None:
    try:
        records = parse_upload(uploaded_file.name, uploaded_file.getvalue())
    except ValueError as exc:
        st.error(str(exc))

if records is None:
    st.info("Choose the sample dataset or upload a CSV/JSON file to start.")
    st.stop()

results = process_records(records)
st.caption(f"Processed {len(results):,} records · Source: {'Built-in sample' if source == 'Explore sample data' else uploaded_file.name}")

st.markdown("### Pipeline summary")
staged = [row for row in results if row["status"] == "Staged"]
review = [row for row in results if row["status"] == "Review"]
quality_rate = len(staged) / len(results) * 100 if results else 0
metric_columns = st.columns(4)
metric_columns[0].metric("Records processed", f"{len(results):,}")
metric_columns[1].metric("Ready to stage", f"{len(staged):,}")
metric_columns[2].metric("Needs review", f"{len(review):,}")
metric_columns[3].metric("Pass rate", f"{quality_rate:.0f}%")

chart_column, checks_column = st.columns([1, 1])
with chart_column:
    st.markdown("#### Routing overview")
    st.bar_chart(
        {"Status": ["Staged", "Review"], "Records": [len(staged), len(review)]},
        x="Status",
        y="Records",
    )
with checks_column:
    st.markdown("#### Quality checks")
    st.markdown(
        "- Required invoice amounts are numeric and finite\n"
        "- Amounts are non-negative\n"
        "- Total reconciles to subtotal plus tax (± $0.01)\n"
        "- Invoice date uses `YYYY-MM-DD`"
    )

st.markdown("### Processed records")
show_review = st.toggle("Show review queue only", value=False)
visible_results = review if show_review else results
display_rows = [
    {**row, "validation_errors": "; ".join(row["validation_errors"]) or "—"}
    for row in visible_results
]
st.dataframe(display_rows, hide_index=True, width="stretch")

download_columns = st.columns(3)
download_columns[0].download_button(
    "Download all results",
    data=_csv_bytes(results),
    file_name="invoice_results.csv",
    mime="text/csv",
    width="stretch",
)
download_columns[1].download_button(
    "Download staged records",
    data=_csv_bytes(staged),
    file_name="staged_invoices.csv",
    mime="text/csv",
    disabled=not staged,
    width="stretch",
)
download_columns[2].download_button(
    "Download review queue",
    data=_csv_bytes(review),
    file_name="invoice_review_queue.csv",
    mime="text/csv",
    disabled=not review,
    width="stretch",
)

with st.expander("About this project"):
    st.write(
        "LedgerLens is a deterministic ETL demonstration: it parses invoice files, "
        "applies validation rules, routes records, and makes outputs downloadable. "
        "Uploaded data is processed in memory and is not written to a database."
    )
