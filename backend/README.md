# Backend

Backend foundation for the AI-Powered Multi-Agent Disaster Management System — Phase 1.

## Technology Stack

* FastAPI
* Uvicorn
* Pydantic
* Pydantic Settings
* pytest

Database and migration components will be added in later backend steps.

## Setup

Create and activate the virtual environment:

```bash
python -m venv .venv
```

Linux/macOS:

```bash
source .venv/bin/activate
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the Backend

From the `backend` directory:

```bash
uvicorn app.main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

## Health Check

```http
GET /health
```

Expected response:

```json
{
  "status": "ok"
}
```

## Run Tests

```bash
pytest
```
