# AI-Powered Multi-Agent Disaster Management System

## Phase 1 — Disaster Incident Management Foundation

A college capstone project focused on developing an AI-powered disaster management platform. **Phase 1** establishes the core disaster incident management foundation, including a FastAPI backend, PostgreSQL database, REST API, and React-based control-center frontend.

> **Phase 1 focuses on the incident-management foundation. Advanced AI, multi-agent, RAG, mapping, weather, authentication, and other planned capabilities are future scope unless explicitly implemented in the repository.**

---

## 1. Project Overview

The system is designed to provide a centralized platform for managing disaster-related incidents.

Phase 1 provides the foundation for:

* Creating disaster incidents
* Viewing reported incidents
* Updating incident information
* Deleting incidents
* Tracking incident severity and status
* Managing incident locations
* Persisting incident data in PostgreSQL
* Providing a responsive disaster-management dashboard
* Exposing incident data through a REST API

The architecture is intentionally modular so that advanced capabilities can be integrated in later phases.

---

## 2. Phase 1 Architecture

```text
┌─────────────────────────────────────┐
│        React + Vite Frontend        │
│       JavaScript / JSX only         │
└──────────────────┬──────────────────┘
                   │
                   │ HTTP REST API
                   ▼
┌─────────────────────────────────────┐
│          FastAPI Backend            │
│           API Routes                │
└──────────────────┬──────────────────┘
                   │
                   ▼
┌─────────────────────────────────────┐
│        Incident Service Layer       │
└──────────────────┬──────────────────┘
                   │
                   ▼
┌─────────────────────────────────────┐
│          SQLAlchemy ORM             │
└──────────────────┬──────────────────┘
                   │
                   ▼
┌─────────────────────────────────────┐
│          PostgreSQL Database        │
└─────────────────────────────────────┘

             Alembic
                │
                ▼
       Database Migrations
```

---

## 3. Technology Stack

### Backend

* Python
* FastAPI
* SQLAlchemy 2.x
* PostgreSQL
* Psycopg 3
* Pydantic v2
* Alembic
* Pytest

### Frontend

* React
* JavaScript
* JSX
* Vite
* ESLint

### Important Frontend Architecture Rule

The frontend is intentionally implemented using:

```text
React + JavaScript + JSX
```

TypeScript is **not used** in Phase 1.

No `.ts` or `.tsx` application files should be introduced unless the project architecture is intentionally changed in a future project decision.

---

## 4. Implemented Phase 1 Features

### Backend

* FastAPI application foundation
* Environment-based configuration
* PostgreSQL connectivity
* SQLAlchemy database configuration
* SQLAlchemy declarative models
* Incident model
* Incident enums
* Pydantic incident schemas
* Incident service layer
* Incident REST API
* CORS configuration
* Alembic database migrations
* Backend automated tests

### Frontend

* Disaster Operations Dashboard
* Real backend incident integration
* Incident summary statistics
* Incident cards
* Incident selection
* Incident details
* Create Incident interface
* Edit Incident interface
* Delete Incident interface
* Form validation
* Loading states
* Error states
* Empty states
* Retry/refresh functionality
* Delete confirmation
* Responsive layout
* Keyboard Escape handling
* FastAPI/PostgreSQL integration

---

## 5. Incident API

The Phase 1 backend exposes the following endpoints:

| Method | Endpoint                       | Purpose              |
| ------ | ------------------------------ | -------------------- |
| GET    | `/health`                      | Backend health check |
| POST   | `/api/incidents`               | Create an incident   |
| GET    | `/api/incidents`               | List incidents       |
| GET    | `/api/incidents/{incident_id}` | Retrieve an incident |
| PATCH  | `/api/incidents/{incident_id}` | Update an incident   |
| DELETE | `/api/incidents/{incident_id}` | Delete an incident   |

The frontend communicates with these endpoints through the centralized API service.

---

## 6. Incident Data Model

The current Incident entity contains:

```text
id
incident_type
title
description
severity
location_text
latitude
longitude
status
created_at
updated_at
```

### Incident Types

```text
FLOOD
EARTHQUAKE
CYCLONE
WILDFIRE
LANDSLIDE
OTHER
```

### Severity Levels

```text
LOW
MEDIUM
HIGH
CRITICAL
```

### Incident Status

```text
REPORTED
UNDER_REVIEW
ACTIVE
RESOLVED
```

New incidents are initially assigned the `REPORTED` status by the backend.

---

## 7. Database Migrations

Alembic is used to manage database schema migrations.

The Phase 1 Incident table is created through the existing Alembic migration system.

Database schema changes should be made through migrations rather than using application-startup `create_all()` behavior.

---

## 8. Backend Setup

### 8.1 Navigate to the backend

```bash
cd backend
```

### 8.2 Create a virtual environment

Windows:

```bash
python -m venv .venv
```

Activate it:

```bash
.venv\Scripts\activate
```

### 8.3 Install dependencies

```bash
pip install -r requirements.txt
```

### 8.4 Configure environment variables

Create:

```text
backend/.env
```

based on:

```text
backend/.env.example
```

Configure the PostgreSQL connection using your local development credentials.

Example:

```text
DATABASE_URL=postgresql+psycopg://<username>:<password>@<host>:<port>/<database>
```

Do **not** commit the real `.env` file.

### 8.5 Run database migrations

From the `backend` directory:

```bash
alembic upgrade head
```

### 8.6 Start the backend

```bash
uvicorn app.main:app --reload
```

The development backend is expected to run on:

```text
http://localhost:8000
```

---

## 9. Frontend Setup

### 9.1 Navigate to the frontend

```bash
cd frontend
```

### 9.2 Install dependencies

```bash
npm install
```

### 9.3 Configure the backend URL

Create:

```text
frontend/.env
```

based on:

```text
frontend/.env.example
```

Development configuration:

```text
VITE_API_BASE_URL=http://localhost:8000
```

### 9.4 Start the frontend

```bash
npm run dev
```

The Vite development server is expected to run on:

```text
http://localhost:5173
```

---

## 10. Testing and Verification

### Backend tests

From `backend`:

```bash
pytest -q
```

### Alembic consistency check

From `backend`:

```bash
alembic check
```

### Frontend lint

From `frontend`:

```bash
npm run lint
```

### Frontend production build

From `frontend`:

```bash
npm run build
```

Phase 1 was also verified through real frontend-to-backend CRUD interaction using the PostgreSQL-backed application.

---

## 11. Environment and Security

Environment-specific configuration is stored outside committed source code.

The repository uses `.env.example` files containing safe example configuration.

Real credentials must remain in local `.env` files and must never be committed.

Generated and environment-specific directories such as the following are excluded from Git:

```text
.env
.venv/
node_modules/
dist/
__pycache__/
.pytest_cache/
coverage/
```

Never place:

* database passwords
* API keys
* access tokens
* secret keys
* production credentials

inside committed source files.

---

## 12. Project Structure

The repository is organized into separate backend and frontend applications.

A simplified structure is:

```text
AI-Disaster-Management-System/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── db/
│   │   ├── schemas/
│   │   └── services/
│   ├── alembic/
│   ├── tests/
│   ├── requirements.txt
│   ├── alembic.ini
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   └── utils/
│   ├── public/
│   ├── package.json
│   ├── package-lock.json
│   └── .env.example
│
├── .gitignore
└── README.md
```

The exact repository structure may evolve as additional phases are developed.

---

## 13. Current Phase 1 Scope

Phase 1 establishes a working disaster incident management foundation.

The completed foundation supports:

```text
Incident Creation
       ↓
PostgreSQL Persistence
       ↓
REST API
       ↓
React Dashboard
       ↓
Incident Management
```

The system has been verified with real database-backed CRUD operations.

---

## 14. Future Scope

The following capabilities are planned for future development and are **not claimed as implemented Phase 1 functionality**:

* AI-based disaster analysis
* Multi-agent orchestration
* SLM/LLM integration
* Retrieval-Augmented Generation (RAG)
* FAISS/vector search
* AI-assisted incident analysis
* Disaster-management chatbot
* Weather integration
* Interactive maps
* Authentication and authorization
* Notifications
* WebSockets / real-time updates
* Redis
* Celery
* Advanced search and filtering
* Pagination
* Analytics and reporting
* Containerization and deployment infrastructure

These features can be integrated on top of the Phase 1 incident-management foundation.

---

## 15. Development Principles

The project follows several principles established during Phase 1:

* Keep frontend and backend responsibilities separated.
* Keep database operations inside the service layer.
* Keep API routes focused on HTTP behavior.
* Use Pydantic schemas for API validation.
* Use Alembic for database migrations.
* Keep configuration environment-based.
* Never commit credentials.
* Avoid unnecessary dependencies.
* Prefer modular and reusable components.
* Keep the frontend JavaScript/JSX based.
* Do not fabricate disaster or incident data.

---

## 16. Phase 1 Status

```text
PHASE 1 STATUS: COMPLETE
```

Phase 1 provides the working foundation required for subsequent development of the planned intelligent disaster-management capabilities.
