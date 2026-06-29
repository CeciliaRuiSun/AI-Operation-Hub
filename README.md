# AI Operations Hub

AI Operations Hub is a production-style internal AI Agent platform built for AI Engineer, Agent Engineer, and Applied AI Engineer portfolio demonstrations. It combines conversational AI, OpenAI tool calling, SQL analytics, document RAG, sandboxed Python data analysis, conversation history, and agent observability in a modern full-stack architecture.

## Architecture

```mermaid
flowchart TD
  User["User"] --> Chat["Next.js Chat UI"]
  Chat --> FastAPI["FastAPI Backend"]
  FastAPI --> Agent["ReAct Agent Loop"]
  Agent --> OpenAI["OpenAI Responses API"]
  Agent --> Tools["Tool Registry"]
  Tools --> SQL["SQL Agent Tool"]
  Tools --> RAG["Document RAG Tool"]
  Tools --> Python["Python Analysis Tool"]
  SQL --> Postgres["PostgreSQL"]
  RAG --> Pgvector["pgvector Chunks"]
  Python --> Sandbox["Sandboxed pandas Runtime"]
  FastAPI --> Runs["agent_runs Traces"]
```

## What Is Included

- ChatGPT-like chat experience with conversation history and tool execution display
- ReAct-style agent orchestration with centralized tool registry
- SQL agent over sample supply-chain tables with read-only validation
- Document RAG pipeline for PDF, DOCX, and TXT uploads with chunk citations
- CSV analysis agent using sandboxed Python, pandas, numpy, and matplotlib
- Agent observability table and admin trace UI
- FastAPI, SQLAlchemy, Alembic, PostgreSQL, pgvector
- Next.js 15, React, TypeScript, TailwindCSS
- Docker and Docker Compose
- Focused backend tests

## Project Structure

```text
backend/
  app/
    api/routes/
    agents/
    tools/
    services/
    models/
    schemas/
    db/
    rag/
    observability/
    core/
    main.py
  alembic/
  tests/
frontend/
  app/
  components/
  hooks/
  lib/
  types/
docs/
docker-compose.yml
```

## Quick Start

1. Copy environment files:

```bash
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env.local
```

2. Add your OpenAI key to `backend/.env`:

```bash
OPENAI_API_KEY=sk-...
```

3. Start the platform:

```bash
docker compose up --build
```

4. Open the app:

- Frontend: [http://localhost:3000](http://localhost:3000)
- Backend health: [http://localhost:8000/health](http://localhost:8000/health)
- API docs: [http://localhost:8000/docs](http://localhost:8000/docs)

The backend runs migrations and seeds sample supply-chain data on startup.

## Local Backend Development

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
alembic upgrade head
python -m app.db.seed
uvicorn app.main:app --reload
```

Run tests:

```bash
cd backend
pytest
```

## Local Frontend Development

```bash
cd frontend
npm install
npm run dev
```

## Environment Variables

Backend:

- `DATABASE_URL`: Async SQLAlchemy PostgreSQL connection string
- `OPENAI_API_KEY`: OpenAI API key
- `OPENAI_MODEL`: GPT model used by the agent
- `OPENAI_EMBEDDING_MODEL`: embedding model for RAG
- `DEFAULT_CHAT_MODEL`: routed model for chat responses
- `DEFAULT_REASONING_MODEL`: routed model for reasoning-heavy tasks
- `DEFAULT_CLASSIFICATION_MODEL`: routed model for classification tasks
- `DEFAULT_EXTRACTION_MODEL`: routed model for extraction and SQL generation tasks
- `DEFAULT_EMBEDDING_MODEL`: routed embedding model
- `EMBEDDING_DIMENSIONS`: pgvector embedding dimension
- `MAX_CONTEXT_MESSAGES`: maximum recent messages included in model context
- `CACHE_ENABLED`: enables the cache abstraction using in-memory cache
- `TOKEN_COST_ENABLED`: enables token and estimated cost tracking
- `UPLOAD_DIR`: uploaded document and CSV storage path
- `ANALYSIS_OUTPUT_DIR`: generated chart artifact path
- `CORS_ORIGINS`: comma-separated frontend origins

Frontend:

- `NEXT_PUBLIC_API_BASE_URL`: FastAPI base URL

## Screenshots

Place portfolio screenshots here after running the app:

- `docs/screenshots/chat.png`
- `docs/screenshots/documents.png`
- `docs/screenshots/analysis.png`
- `docs/screenshots/admin.png`

## Security Notes

- SQL execution is restricted to a single `SELECT` or `WITH` statement and blocks write/DDL keywords.
- Python analysis validates imports and blocks high-risk calls before running code with a timeout.
- The current version is designed for internal demo use; authentication and authorization are roadmap items.

## Roadmap

Version 2:

- Login
- RBAC
- User Management
- Approval Workflow

Version 3:

- Multi-Agent System
- Planner Agent
- Analyst Agent
- Report Agent
