# AI Due Diligence Copilot

A local, fictional-company due diligence MVP. The Northstar Industrial Systems workspace is prepopulated and starts without API credentials. Chat responses use deterministic keyword retrieval and source excerpts; the interface labels this as simulated output. It does not call an LLM or generate embeddings.

## Run locally

Python 3.10+ is recommended.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload
```

Open http://127.0.0.1:8000. On macOS/Linux, activate with `source .venv/bin/activate`.

Uploaded document chunks and report history are stored in `data.json` beside the app. Supported formats: PDF, DOCX, TXT, CSV, XLSX and XLS (25 MB maximum). PDF/DOCX/spreadsheet extractors use PyMuPDF, python-docx, and openpyxl.

## Docker

```sh
docker compose up --build
```

## Functionality

- Northstar fictional workspace with FY2023–FY2025 financial data and six sample source documents.
- Dashboard, financial history, evidence-ranked risk list and retrieval chat.
- Upload and local extraction into searchable source chunks; source metadata retained.
- Markdown report creation and download.
- Demo is local-first; no provider credentials are needed.

## Current limits

This MVP uses local JSON persistence, deterministic lexical retrieval and fixed demo risk findings. It has no authentication, PostgreSQL, vector embeddings, LLM provider, PDF export, or automated test suite. Uploaded files are not retained, only extracted chunks. Demo records reset if `data.json` is deleted. This is a diligence aid, not investment advice.
