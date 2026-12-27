# LedgerLens

LedgerLens is a portfolio-ready invoice ETL and data-quality workbench. Upload a CSV or JSON file, run deterministic invoice checks, review exceptions, and export staged and review-queue records.

## Features

- CSV and JSON ingestion, including JSON arrays and `{"records": [...]}` payloads
- Validation for numeric finite amounts, non-negative amounts, total reconciliation, and ISO invoice dates
- Clear staged/review routing with an interactive summary and review filter
- CSV downloads for all processed records, staged records, and review items
- In-memory processing; uploaded records are not persisted by the web app

## Run locally

Python 3.10 or newer is recommended.

```bash
python -m venv .venv
```

Activate the environment, then install and run:

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit. Choose **Explore sample data** to try the dashboard, or upload a `.csv` or `.json` file.

CSV files need a header row. The minimum validated columns are `subtotal`, `tax`, `total`, and `invoice_date` (`YYYY-MM-DD`). Other columns, such as `invoice_id` and `vendor`, are preserved in the output.

JSON input can be one invoice object, an array of invoice objects, or an object with a `records` array.

## Tests

```bash
python -m pytest -q
```

## Deploy on Streamlit Community Cloud

1. Push this project to a GitHub repository.
2. In Streamlit Community Cloud, create an app from that repository.
3. Set the main file path to `app.py` and deploy.

No API key or secrets are required for the current deterministic pipeline. The optional LLM extractor in `src/extractor.py` is not used by this dashboard.

## Project layout

- `app.py` — Streamlit dashboard
- `src/ingestion.py` — CSV/JSON parsing
- `src/validator.py` — invoice quality rules
- `src/pipeline.py` — record routing and existing file-based scaffold
- `tests/` — focused validation and ingestion tests
