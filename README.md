# AI Due Diligence Copilot

A local-first MVP for reviewing a fictional company’s diligence workspace. The demo is deterministic: it uses keyword-based retrieval and seeded findings, and does not call an LLM or create embeddings.

## Features

- Fictional Northstar Industrial Systems workspace with sample financial history and source documents
- PDF, DOCX, TXT, CSV, XLSX and XLS extraction; uploads are limited to 25 MB
- Evidence-ranked risk list and retrieval chat with source excerpts
- Markdown report generation and download
- Local JSON persistence; no provider credentials required

## Architecture

```mermaid
flowchart LR
  Browser[HTML + CSS + JavaScript] -->|HTTP| API[FastAPI]
  API --> Extract[Document extractors]
  Extract --> Chunks[Local searchable chunks]
  API --> Data[(data.json)]
  API --> Retrieve[Deterministic keyword retrieval]
  Retrieve --> Browser
```

## Run locally

Python 3.10+:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000`. On macOS/Linux, activate with `source .venv/bin/activate`.

The app stores extracted chunks and report history in `data.json` beside the application by default. Set `DATA_FILE` to choose another path.

## Docker

```sh
docker compose up --build
```

The published port binds to loopback (`127.0.0.1:8000`).

## Checks

- Focused upload-limit test: `python -m unittest discover -s tests -v` — 1 passed
- Manual loopback smoke check of `/api/health`, `/api/workspace` and `/openapi.json` passed

## Limits and safety

This is a demo, not investment advice or a production diligence system. It has no authentication, multi-user access, database server, vector search, LLM provider or PDF report export. Uploaded file bytes are processed for extraction; extracted chunks are persisted locally. Keep the service on a trusted local machine. No license file is currently included.
