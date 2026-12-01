# Progress

## Completed

- Inspected the workspace; it was empty, so implemented a compact Python/FastAPI and vanilla JS MVP.
- Added fictional Northstar workspace data, dashboard, financial history, evidence-linked risks, and chat using deterministic keyword retrieval.
- Added TXT/CSV processing and optional PDF, DOCX, XLSX/XLS extraction with source locations and chunk storage.
- Added local JSON persistence, report generation, Markdown export, Docker setup, and run instructions.
- Clearly labeled demo data and simulated analysis. No credentials or external paid AI APIs are used.
- Python syntax check (`py_compile`) and JavaScript syntax check (`node --check`) completed successfully.

## Remaining

- Authentication and multi-user permissions.
- PostgreSQL schema/storage and vector retrieval.
- Optional provider-backed LLM and embedding implementations.
- PDF report export and broader end-to-end/automated test coverage.
- Validate Docker image startup; only the Docker CLI presence is known so far.

## Known issues

- Demo risk assessments are seeded rules and do not recalculate from new uploads.
- Retrieval is lexical and can return incomplete evidence; verify citations against original files.
- Spreadsheet extraction requires the declared optional dependencies installed.
- Uploaded source files themselves are not retained, only extracted text chunks.
- FastAPI and its declared requirements are not installed in the current environment, so HTTP workflow/API tests could not run here.

## Exact next steps

1. Install `requirements.txt` in a Python virtual environment.
2. Run `uvicorn main:app --reload` and open `http://127.0.0.1:8000`.
3. Exercise demo chat/report and upload a real PDF; inspect citation locations.
4. Add API and extraction tests, then migrate local JSON persistence to PostgreSQL if needed.
