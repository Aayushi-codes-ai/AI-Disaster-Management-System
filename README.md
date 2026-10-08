# AI-Powered Multi-Agent Disaster Management System

An AI-assisted disaster management platform that combines incident management, a PostgreSQL-backed database, a React dashboard, and a Gemini-powered multi-agent analysis pipeline to support disaster-response decision-making.

**Project status:** Incident management and Gemini-powered AI analysis are implemented. Additional integrations and deployment capabilities remain future scope.

## 1. Project Overview

During disasters, responders need to organize incident information, assess urgency, and identify appropriate response actions quickly.

This project provides a centralized dashboard for managing disaster incidents and analyzing them using a multi-agent AI architecture. Users can create, view, update, and delete incidents, then request AI analysis to obtain structured recommendations and response resources.

The application combines:

* **React + Vite:** Interactive disaster-management dashboard.
* **FastAPI:** REST API and backend application logic.
* **PostgreSQL:** Persistent incident storage.
* **SQLAlchemy + Alembic:** Database access and schema migrations.
* **Google Gemini API:** Language-model-powered incident analysis.
* **Multi-agent orchestration:** A coordinator selects relevant specialized agents for an incident.
* **Pydantic:** Request validation and structured data models.
* **Pytest:** Backend automated testing.

## 2. Key Features

### Incident Management

* Create and report disaster incidents.
* View and select existing incidents.
* Update incident information.
* Delete incidents.
* Track severity, status, and location details.
* Persist incident data in PostgreSQL.
* Display incident information through a dashboard.

### AI-Powered Incident Analysis

* Analyze existing incidents using the Gemini API.
* Use a coordinator agent to determine which specialized agents are relevant.
* Generate structured AI analysis results.
* Present the results in the React dashboard.
* Provide response recommendations, resource suggestions, and confidence information where returned by the relevant agent.

### Multi-Agent Architecture

The system includes specialized agents for different disaster-response responsibilities:

* **Coordinator Agent:** Determines which agents are needed for a particular incident.
* **Rescue Agent:** Produces rescue-related recommendations and resource suggestions.
* **Medical Agent:** Produces medical-response recommendations.
* **Route Agent:** Supports route-related analysis.
* **Weather Agent:** Provides a dedicated component for weather-related analysis.

The coordinator selects agents according to the incident and analysis requirements. Not every agent must run for every incident.

Agent availability and the completeness of external data integrations may vary. AI recommendations are decision-support outputs and must be reviewed by responsible personnel rather than treated as verified emergency instructions.

## 3. System Architecture

```text
┌──────────────────────────────────────┐
│          React + Vite UI             │
│   Incident Dashboard and AI Results  │
└───────────────────┬──────────────────┘
                    │ HTTP REST API
                    ▼
┌──────────────────────────────────────┐
│             FastAPI                  │
│         API Routes and Logic         │
└───────────────────┬──────────────────┘
                    │
          ┌─────────┴──────────┐
          ▼                    ▼
┌───────────────────┐  ┌───────────────────┐
│ Incident Service  │  │ AI Analysis Flow  │
└─────────┬─────────┘  └─────────┬─────────┘
          │                      ▼
          │             ┌───────────────────┐
          │             │ Coordinator Agent │
          │             └─────────┬─────────┘
          │                       ▼
          │             ┌───────────────────┐
          │             │ Specialized Agents│
          │             │ Rescue, Medical,  │
          │             │ Route, Weather    │
          │             └─────────┬─────────┘
          │                       ▼
          │             ┌───────────────────┐
          │             │ Google Gemini API │
          │             └─────────┬─────────┘
          │                       │
          ▼                       ▼
┌───────────────────┐  ┌───────────────────┐
│ SQLAlchemy ORM    │  │ Structured AI     │
│                   │  │ Analysis Results  │
└─────────┬─────────┘  └─────────┬─────────┘
          │                      │
          ▼                      ▼
┌───────────────────┐  ┌───────────────────┐
│   PostgreSQL      │  │    React UI       │
└───────────────────┘  └───────────────────┘

Alembic → Database Migrations
```

## 4. Technology Stack

### Backend

* Python
* FastAPI
* SQLAlchemy 2.x
* PostgreSQL
* Psycopg 3
* Pydantic v2
* Alembic
* Pytest

### AI and Language Models

* Google Gemini API
* Python-based LLM provider abstraction
* Coordinator-based multi-agent orchestration
* Structured agent outputs and response validation

### Frontend

* React
* JavaScript
* JSX
* Vite
* ESLint

**Frontend architecture:** The application uses JavaScript and JSX rather than TypeScript.

## 5. Incident REST API

The incident-management API exposes the following endpoints:

| Method | Endpoint                               | Purpose                         |
| ------ | -------------------------------------- | ------------------------------- |
| GET    | `/health`                              | Backend health check            |
| POST   | `/api/incidents`                       | Create an incident              |
| GET    | `/api/incidents`                       | List incidents                  |
| GET    | `/api/incidents/{incident_id}`         | Retrieve an incident            |
| PATCH  | `/api/incidents/{incident_id}`         | Update an incident              |
| DELETE | `/api/incidents/{incident_id}`         | Delete an incident              |
| POST   | `/api/incidents/{incident_id}/analyze` | Run AI analysis for an incident |

The AI analysis endpoint coordinates the relevant agents and returns the analysis result to the frontend. Exact response fields depend on the implemented response schemas and the agents selected for the incident.

Interactive API documentation is available through FastAPI at `/docs` when the backend is running.

## 6. Incident Data Model

The incident entity includes fields for:

* `id`
* `incident_type`
* `title`
* `description`
* `severity`
* `location_text`
* `latitude`
* `longitude`
* `status`
* `created_at`
* `updated_at`

### Incident Types

* `FLOOD`
* `EARTHQUAKE`
* `CYCLONE`
* `WILDFIRE`
* `LANDSLIDE`
* `OTHER`

### Severity Levels

* `LOW`
* `MEDIUM`
* `HIGH`
* `CRITICAL`

### Incident Statuses

* `REPORTED`
* `UNDER_REVIEW`
* `ACTIVE`
* `RESOLVED`

New incidents are initially assigned the `REPORTED` status by the backend.

## 7. Repository Structure

```text
AI-Disaster-Management-System/
│
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   │   └── llm/
│   │   │       ├── factory.py
│   │   │       └── gemini.py
│   │   ├── api/
│   │   ├── core/
│   │   ├── db/
│   │   ├── schemas/
│   │   └── services/
│   ├── alembic/
│   ├── tests/
│   ├── run_gemini_models.py
│   ├── run_gemini_smoke.py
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

The tree is a simplified overview; individual files and directories may evolve as development continues.

## 8. Prerequisites

Install the following before running the application:

* Python compatible with the backend dependencies.
* Node.js and npm.
* PostgreSQL.
* A Google Gemini API key with access to a supported model.

Network access is required for API-based Gemini inference.

## 9. Backend Setup

### Step 1: Clone the repository

```bash
git clone https://github.com/expeliarmus-18/AI-Disaster-Management-System.git
cd AI-Disaster-Management-System
```

### Step 2: Create and activate a virtual environment

From the repository root:

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### Step 3: Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### Step 4: Configure environment variables

Create `backend/.env` using `backend/.env.example` as a reference.

Configure the PostgreSQL connection and the Gemini credentials/provider settings required by the current application configuration.

For example, the database URL follows this format:

```dotenv
DATABASE_URL=postgresql+psycopg://<username>:<password>@localhost:5432/disaster_management
```

Use the actual variable names defined in the repository's configuration files for Gemini. Keep the API key in your local environment file; never commit the key or share it publicly.

### Step 5: Create the database

Create a PostgreSQL database named `disaster_management`, or configure the application to use another database that you have created.

Ensure PostgreSQL is running before starting the application.

### Step 6: Apply database migrations

From the `backend` directory:

```powershell
alembic upgrade head
```

### Step 7: Start the backend

```powershell
uvicorn app.main:app --reload
```

The backend should be available at:

`http://localhost:8000`

API documentation:

`http://localhost:8000/docs`

## 10. Frontend Setup

Open a second terminal at the repository root.

### Step 1: Install dependencies

```powershell
cd frontend
npm install
```

### Step 2: Configure the backend URL

If required by the current frontend configuration, create `frontend/.env` using `frontend/.env.example`.

The development API URL is:

```dotenv
VITE_API_BASE_URL=http://localhost:8000
```

### Step 3: Start the frontend

```powershell
npm run dev
```

The dashboard should be available at:

`http://localhost:5173`

Keep the backend, PostgreSQL, and frontend running while testing the complete application.

## 11. Running AI Analysis

1. Start PostgreSQL and the FastAPI backend.
2. Start the Vite development server.
3. Open the dashboard in your browser.
4. Select an existing incident or create a new one.
5. Use the dashboard's **Analyze with AI** action.
6. Review the generated analysis and the outputs of the agents selected for that incident.

Successful AI analysis depends on valid provider configuration, network access, API availability, and a supported Gemini model.

The language model is accessed through the Gemini API. This project integrates a pretrained model; it does not claim to train a language model from scratch or fine-tune Gemini.

## 12. Testing and Verification

Run backend tests from the `backend` directory:

```powershell
python -m pytest -q
```

Check database migration consistency:

```powershell
alembic check
```

Run frontend linting from the `frontend` directory:

```powershell
npm run lint
```

Build the frontend for production:

```powershell
npm run build
```

The incident-management workflow, database-backed CRUD operations, frontend build, frontend linting, and Gemini-powered AI analysis have been exercised during development. Re-run the commands above after making changes to verify your local environment.

The optional Gemini smoke-test scripts can be used to check provider/model behavior according to their implementation. They require appropriate provider configuration and may make external API requests.

## 13. Security and Configuration

* Keep real credentials in local `.env` files.
* Do not commit API keys, access tokens, database passwords, or production credentials.
* Keep `.env.example` files limited to placeholders and safe defaults.
* Avoid exposing secrets in logs, screenshots, test output, or public repository issues.
* Keep `.venv/`, `node_modules/`, generated build files, and other local artifacts out of Git where appropriate.
* Review changes before committing and pushing them.

## 14. Current Scope and Limitations

The implemented application combines incident management with Gemini-powered multi-agent analysis.

The system is a prototype for academic demonstration and decision support. Its AI outputs may be incomplete or incorrect and should not replace verified emergency-service information or decisions made by trained responders.

The presence of a specialized agent does not necessarily mean that it has access to a live external data source. In particular, live weather feeds, verified route calculations, and real-time emergency resource availability should only be considered supported when the corresponding integrations have been implemented and validated.

## 15. Future Scope

Potential future improvements include:

* Retrieval-Augmented Generation (RAG) using verified disaster-response documents.
* Vector search and FAISS integration.
* Live weather-service integration.
* Mapping and validated route calculation.
* Emergency-service and resource availability integration.
* User authentication and role-based authorization.
* Notifications and real-time updates.
* Advanced incident search, filtering, and pagination.
* Analytics and reporting dashboards.
* Deployment using Docker and cloud infrastructure.
* More extensive integration tests and evaluation of AI recommendations.

These items are future enhancements unless explicitly implemented and verified in the repository.

## 16. Project Goals

The project aims to demonstrate how conventional web application architecture can be combined with language-model-powered agents to support disaster-response workflows.

Its main goals are to:

* Centralize disaster incident information.
* Provide persistent incident management.
* Use a coordinator to select relevant AI agents.
* Generate structured response recommendations.
* Present the results in an accessible dashboard.
* Maintain a modular architecture that can support future integrations.

## 17. Project Status

**Incident management:** Implemented
**FastAPI and PostgreSQL integration:** Implemented
**React dashboard:** Implemented
**Gemini API integration:** Implemented
**Coordinator and specialized agent workflow:** Implemented
**AI results displayed in the dashboard:** Verified during development
**Additional live integrations and production deployment:** Future scope

---

**Repository:** [AI-Disaster-Management-System](https://github.com/expeliarmus-18/AI-Disaster-Management-System)
