# CareerVerse — Personalized Multi-Agent Career Guidance System

CareerVerse is a production-ready, multi-agent AI backend that helps users navigate their career journey. It combines real-time job data, vector search, and Google Gemini to deliver personalized learning roadmaps and intelligent job matching.

---

## Table of Contents

- [Project Overview](#project-overview)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Agents](#agents)
  - [Agent 3 — Learning Path Planner](#agent-3--learning-path-planner)
  - [Agent 4 — Job Matching Agent](#agent-4--job-matching-agent)
- [Database Schema](#database-schema)
- [API Reference](#api-reference)
- [Configuration](#configuration)
- [Installation](#installation)
- [Running the Application](#running-the-application)
- [Running Tests](#running-tests)
- [Error Handling](#error-handling)
- [Design Principles](#design-principles)

---

## Project Overview

CareerVerse is built as a collection of specialized AI agents, each responsible for a distinct part of the career guidance pipeline. This repository contains:

| Agent | Responsibility |
|-------|---------------|
| Agent 3 | Learning Path Planner — generates week-by-week skill roadmaps |
| Agent 4 | Job Matching Agent — ranks live job listings against user profiles |

Both agents share a common configuration layer (`core/`) and are mounted on a single FastAPI application (`main.py`), but each can also run independently.

---

## Architecture

```
HTTP Request
     │
     ▼
FastAPI Router
     │
     ▼
LangGraph Workflow (StateGraph)
     │
     ├── ChromaDB  ──── BAAI/bge-small-en embeddings
     │
     ├── Google Gemini 1.5 Flash
     │
     └── PostgreSQL (SQLAlchemy async)
```

Each agent is implemented as a **LangGraph StateGraph** — a directed acyclic graph of pure functions that transforms a typed state object step by step. This makes the workflow easy to test, extend, and observe.

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Web Framework | FastAPI 0.111 (async) |
| Data Validation | Pydantic v2 |
| ORM | SQLAlchemy 2.0 (async) |
| Database | PostgreSQL + asyncpg |
| AI Orchestration | LangGraph + LangChain |
| LLM | Google Gemini 1.5 Flash |
| Embeddings | BAAI/bge-small-en (sentence-transformers) |
| Vector Database | ChromaDB |
| HTTP Client | httpx (async) |
| Retry Logic | tenacity |
| Testing | pytest + pytest-asyncio + pytest-mock |
| Config | pydantic-settings + python-dotenv |

---

## Project Structure

```
agentverse/
│
├── main.py                          # Combined FastAPI app (both agents)
├── requirements.txt
├── pytest.ini
├── .env                             # Environment variables (not committed)
│
├── core/
│   ├── __init__.py
│   └── config.py                   # Shared Settings via pydantic-settings
│
├── agents/
│   ├── __init__.py
│   │
│   ├── learning_path/               # Agent 3
│   │   ├── __init__.py
│   │   ├── main.py                  # Standalone entry point (port 8001)
│   │   ├── router.py                # FastAPI route definitions
│   │   ├── service.py               # LangGraph workflow
│   │   ├── prompt.py                # Gemini prompt builder
│   │   ├── schemas.py               # Pydantic request/response models
│   │   ├── models.py                # SQLAlchemy ORM models
│   │   ├── database.py              # Async engine + session factory
│   │   ├── crud.py                  # DB read/write operations
│   │   └── utils.py                 # ChromaDB vector search
│   │
│   └── job_matching/                # Agent 4
│       ├── __init__.py
│       ├── main.py                  # Standalone entry point (port 8002)
│       ├── router.py                # FastAPI route definitions
│       ├── service.py               # LangGraph workflow
│       ├── prompt.py                # Gemini prompt builder
│       ├── schemas.py               # Pydantic request/response models
│       ├── models.py                # SQLAlchemy ORM models
│       ├── database.py              # Async engine + session factory
│       ├── crud.py                  # DB read/write operations
│       ├── ranking.py               # Skill/experience/location scoring
│       └── api_clients.py           # RemoteOK, Adzuna, Jooble clients
│
└── tests/
    ├── __init__.py
    ├── test_learning_path.py        # Agent 3 unit + integration tests
    └── test_job_matching.py         # Agent 4 unit + integration tests
```

---

## Agents

---

### Agent 3 — Learning Path Planner

Receives a user's current skills and career goal, then generates a personalized week-by-week learning roadmap with resources, mini projects, estimated hours, and motivational tips.

#### Workflow

```
POST /api/learning-path/generate
          │
          ▼
   [1] Validate Input (Pydantic)
          │
          ▼
   [2] ChromaDB Search
       Query: missing_skills → BAAI/bge-small-en embeddings
       Collection: learning_resources
       Returns: courses, docs, YouTube links, practice sites
       (gracefully returns [] on failure)
          │
          ▼
   [3] Gemini Prompt
       Sends: career_goal + current_skills + missing_skills + retrieved_resources
       Rules enforced in prompt:
         • Prioritize skills by dependency order
         • Beginner-friendly resources first
         • Official docs always included
         • One mini project per module
         • 8–15 estimated hours per week
         • Motivational tip per week
         • No topic repetition
         • Difficulty: Beginner | Intermediate | Advanced
          │
          ▼
   [4] Parse JSON Response
       Strips markdown fences if present
       Validates against LearningPathResponse schema
          │
          ▼
   [5] Save to PostgreSQL
       learning_paths + learning_modules (atomic flush + commit)
          │
          ▼
   [6] Return LearningPathResponse
```

#### LangGraph Nodes

| Node | Function | Description |
|------|----------|-------------|
| `retrieve` | `_retrieve_resources` | Queries ChromaDB with skill embeddings |
| `generate` | `_call_gemini` | Sends structured prompt to Gemini 1.5 Flash |
| `parse` | `_parse_response` | Parses and validates JSON from LLM response |

#### Input

```json
{
  "user_id": 1,
  "career_goal": "Full Stack Developer",
  "current_skills": ["HTML", "CSS", "JavaScript"],
  "missing_skills": ["React", "Node.js", "Docker", "AWS", "Git"]
}
```

#### Output

```json
{
  "career_goal": "Full Stack Developer",
  "estimated_duration": "8 Weeks",
  "roadmap": [
    {
      "week": 1,
      "skill": "React",
      "objective": "Understand React fundamentals and build component-based UIs",
      "topics": ["JSX", "Components", "Props", "State", "Hooks"],
      "resources": [
        { "title": "React Official Docs", "type": "Documentation" },
        { "title": "freeCodeCamp React Course", "type": "Course" },
        { "title": "Traversy Media React Crash Course", "type": "YouTube" }
      ],
      "practice": ["Build a counter app", "Create a reusable button component"],
      "mini_project": "Todo App with CRUD operations",
      "estimated_hours": 12,
      "difficulty": "Beginner",
      "motivational_tip": "Every expert was once a beginner. Your first component is the hardest!"
    }
  ]
}
```

#### Roadmap Module Fields

| Field | Type | Description |
|-------|------|-------------|
| `week` | int | Week number in the roadmap |
| `skill` | string | Skill being learned this week |
| `objective` | string | One-line learning goal |
| `topics` | list[string] | Specific topics covered |
| `resources` | list[Resource] | Recommended learning materials |
| `practice` | list[string] | Hands-on exercises |
| `mini_project` | string | End-of-week project |
| `estimated_hours` | int | Suggested study hours |
| `difficulty` | string | Beginner / Intermediate / Advanced |
| `motivational_tip` | string | Encouragement message |

#### Key Files

- `service.py` — LangGraph StateGraph with 3 nodes: retrieve → generate → parse
- `prompt.py` — Builds the structured Gemini prompt with all 8 rules
- `utils.py` — ChromaDB singleton client with `BAAI/bge-small-en` embeddings; returns `[]` on any failure so the agent never crashes due to vector DB unavailability
- `crud.py` — `save_learning_path` uses `flush()` to get the path ID before inserting modules, then commits atomically
- `schemas.py` — Full Pydantic v2 models with `field_validator` for empty-string and empty-list guards

---

### Agent 4 — Job Matching Agent

Analyzes the user's skills, experience, and career goal against live job listings from multiple APIs, scores each job using a weighted algorithm, enriches results with Gemini AI analysis, and returns ranked recommendations.

#### Workflow

```
POST /api/jobs/match
          │
          ▼
   [1] Validate Input (Pydantic)
          │
          ▼
   [2] Fetch Jobs (concurrent)
       asyncio.gather(RemoteOK, Adzuna, Jooble)
       Each provider: 3 retries, exponential backoff
       Deduplication by (title.lower(), company.lower())
          │
          ▼
   [3] Rank Jobs
       For each job:
         Skill Score   = matched_skills / total_required_skills  × 70%
         Experience    = keyword match in job title               × 20%
         Location      = preferred vs job location                × 10%
         Final Score   = sum → 0–100
       Sort descending → Top 10
          │
          ▼
   [4] Gemini Analysis
       Sends top 10 jobs + user profile
       Returns per-job: match reason, gap reason,
       skills to learn, resume tip, interview tip, salary estimate
       (non-fatal: falls back to score-only if Gemini fails)
          │
          ▼
   [5] Merge Results
       Combines algorithmic scores with AI narrative
          │
          ▼
   [6] Save to PostgreSQL
       Upserts jobs table, inserts user_matches
          │
          ▼
   [7] Return JobMatchResponse
```

#### LangGraph Nodes

| Node | Function | Description |
|------|----------|-------------|
| `fetch` | `_fetch_jobs` | Concurrent multi-provider job fetch + dedup |
| `rank` | `_rank_jobs` | Weighted scoring algorithm |
| `analyze` | `_call_gemini` | AI narrative enrichment per job |
| `build` | `_build_results` | Merges scores + AI into final response |

#### Ranking Algorithm

```
Final Score = (skill_ratio × 0.70) + (exp_ratio × 0.20) + (loc_ratio × 0.10) × 100

skill_ratio   = matched_skills / total_job_skills
exp_ratio     = 1.0 if job title contains experience-level keywords, else 0.5
loc_ratio     = 1.0 if location matches preference, else 0.3

Experience keyword map:
  fresher  → ["fresher", "entry", "junior", "graduate", "intern", "0-1", "0-2"]
  junior   → ["junior", "entry", "1-2", "1-3"]
  mid      → ["mid", "2-4", "3-5", "intermediate"]
  senior   → ["senior", "lead", "5+", "principal"]
```

#### Job API Providers

| Provider | Type | Auth Required | Notes |
|----------|------|--------------|-------|
| RemoteOK | Free public API | No | Remote jobs only; returns tags as skills |
| Adzuna | REST API | `ADZUNA_APP_ID` + `ADZUNA_API_KEY` | US jobs; salary range included |
| Jooble | REST API | `JOOBLE_API_KEY` | Global; POST-based search |

All providers use:
- `httpx.AsyncClient` with 10s timeout
- `tenacity` retry: 3 attempts, exponential backoff (1s → 5s), on `TimeoutException` and `NetworkError`
- `asyncio.gather(return_exceptions=True)` — one failing provider never blocks others

#### Input

```json
{
  "user_id": 1,
  "career_goal": "Backend Developer",
  "skills": ["Python", "FastAPI", "SQL", "Git"],
  "experience": "Fresher",
  "preferred_location": "Remote"
}
```

#### Output

```json
{
  "recommended_jobs": [
    {
      "company": "Acme Corp",
      "position": "Junior Backend Developer",
      "match_percentage": 92.0,
      "salary": "$70,000 - $90,000",
      "location": "Remote",
      "missing_skills": ["Docker", "AWS"],
      "reason": "Strong Python and FastAPI skills align well with the role requirements.",
      "url": "https://remoteok.com/jobs/123"
    }
  ]
}
```

#### Key Files

- `service.py` — LangGraph StateGraph with 4 nodes: fetch → rank → analyze → build
- `api_clients.py` — Three async provider clients + `fetch_all_jobs` aggregator with deduplication
- `ranking.py` — Pure functions: `_skill_score`, `_experience_score`, `_location_score`, `score_job`, `rank_jobs`
- `prompt.py` — Builds Gemini prompt requesting per-job match/gap analysis, skill suggestions, resume and interview tips
- `crud.py` — `upsert_job` prevents duplicate job records; `save_matches` bulk-inserts user match records

---

## Database Schema

### Agent 3 Tables

#### `learning_paths`

| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER PK | Auto-increment |
| `user_id` | INTEGER | Foreign reference to user |
| `career_goal` | VARCHAR(255) | Target career |
| `duration` | VARCHAR(50) | e.g. "8 Weeks" |
| `created_at` | DATETIME | UTC timestamp |

#### `learning_modules`

| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER PK | Auto-increment |
| `learning_path_id` | INTEGER FK | References `learning_paths.id` |
| `week` | INTEGER | Week number |
| `skill` | VARCHAR(100) | Skill name |
| `topics` | JSON | List of topic strings |
| `hours` | FLOAT | Estimated study hours |
| `status` | VARCHAR(50) | pending / in_progress / completed |

#### `progress`

| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER PK | Auto-increment |
| `user_id` | INTEGER | User reference |
| `module_id` | INTEGER FK | References `learning_modules.id` |
| `completed` | BOOLEAN | Completion flag |
| `percentage` | FLOAT | 0.0 – 100.0 |

### Agent 4 Tables

#### `jobs`

| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER PK | Auto-increment |
| `title` | VARCHAR(255) | Job title |
| `company` | VARCHAR(255) | Company name |
| `location` | VARCHAR(255) | Job location |
| `salary` | VARCHAR(100) | Salary range string |
| `skills` | JSON | Required skills list |
| `url` | TEXT | Job listing URL |

#### `user_matches`

| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER PK | Auto-increment |
| `user_id` | INTEGER | User reference |
| `job_id` | INTEGER FK | References `jobs.id` |
| `match_percentage` | FLOAT | 0.0 – 100.0 |
| `reason` | TEXT | AI-generated match explanation |
| `created_at` | DATETIME | UTC timestamp |

#### `saved_jobs`

| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER PK | Auto-increment |
| `user_id` | INTEGER | User reference |
| `job_id` | INTEGER FK | References `jobs.id` |

---

## API Reference

### Agent 3 — Learning Path

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/learning-path/generate` | Generate a personalized learning roadmap |
| `GET` | `/api/learning-path/{user_id}` | Retrieve latest roadmap for a user |
| `PUT` | `/api/learning-path/progress` | Update module completion progress |
| `DELETE` | `/api/learning-path/{id}` | Delete a learning path by ID |

#### POST `/api/learning-path/generate`

Request body:
```json
{
  "user_id": 1,
  "career_goal": "Full Stack Developer",
  "current_skills": ["HTML", "CSS", "JavaScript"],
  "missing_skills": ["React", "Node.js", "Docker", "AWS", "Git"]
}
```

Response: `201 Created` — `LearningPathResponse`

#### PUT `/api/learning-path/progress`

Request body:
```json
{
  "user_id": 1,
  "module_id": 3,
  "completed": true,
  "percentage": 100.0
}
```

Response: `200 OK` — `ProgressResponse`

---

### Agent 4 — Job Matching

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/jobs/match` | Match user profile against live jobs |
| `GET` | `/api/jobs/recommended/{user_id}` | Get previously matched jobs for a user |
| `POST` | `/api/jobs/bookmark` | Bookmark a job |
| `DELETE` | `/api/jobs/bookmark/{id}` | Remove a bookmark |

#### POST `/api/jobs/match`

Request body:
```json
{
  "user_id": 1,
  "career_goal": "Backend Developer",
  "skills": ["Python", "FastAPI", "SQL", "Git"],
  "experience": "Fresher",
  "preferred_location": "Remote"
}
```

Response: `200 OK` — `JobMatchResponse`

#### POST `/api/jobs/bookmark`

Request body:
```json
{
  "user_id": 1,
  "job_id": 42
}
```

Response: `201 Created` — `BookmarkResponse`

---

### Health Check

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Service liveness check |

Response:
```json
{ "status": "ok" }
```

---

## Configuration

Copy `.env` and fill in your credentials:

```env
# PostgreSQL
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/careerverse

# Google Gemini
GEMINI_API_KEY=your_gemini_api_key

# ChromaDB
CHROMA_HOST=localhost
CHROMA_PORT=8000

# Job APIs (optional — agents degrade gracefully if missing)
ADZUNA_APP_ID=your_adzuna_app_id
ADZUNA_API_KEY=your_adzuna_api_key
JOOBLE_API_KEY=your_jooble_api_key
```

All settings are loaded via `core/config.py` using `pydantic-settings`. Missing optional API keys cause those providers to be silently skipped.

---

## Installation

**Prerequisites:** Python 3.12+, PostgreSQL, ChromaDB server

```bash
# 1. Clone the repository
git clone https://github.com/your-org/agentverse.git
cd agentverse

# 2. Create and activate virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
copy .env .env.local
# Edit .env.local with your credentials

# 5. Create database tables
# Run your Alembic migrations or use SQLAlchemy create_all:
python -c "
import asyncio
from agents.learning_path.database import engine, Base as LPBase
from agents.learning_path import models as lp_models
from agents.job_matching.database import engine as jm_engine, Base as JMBase
from agents.job_matching import models as jm_models

async def create():
    async with engine.begin() as conn:
        await conn.run_sync(LPBase.metadata.create_all)
    async with jm_engine.begin() as conn:
        await conn.run_sync(JMBase.metadata.create_all)

asyncio.run(create())
"
```

---

## Running the Application

### Combined (both agents on one server)

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

Interactive API docs: http://localhost:8000/docs

### Agent 3 standalone

```bash
python -m agents.learning_path.main
# Runs on http://localhost:8001
```

### Agent 4 standalone

```bash
python -m agents.job_matching.main
# Runs on http://localhost:8002
```

---

## Running Tests

```bash
# All tests
pytest

# With verbose output
pytest -v

# Agent 3 only
pytest tests/test_learning_path.py -v

# Agent 4 only
pytest tests/test_job_matching.py -v

# With coverage
pip install pytest-cov
pytest --cov=agents --cov-report=term-missing
```

### Test Coverage

#### Agent 3 Tests (`test_learning_path.py`)

| Test | Type | What it verifies |
|------|------|-----------------|
| `test_request_rejects_empty_career_goal` | Unit | Pydantic rejects blank career_goal |
| `test_request_rejects_empty_missing_skills` | Unit | Pydantic rejects empty missing_skills list |
| `test_valid_request` | Unit | Valid input passes schema validation |
| `test_prompt_contains_career_goal` | Unit | Prompt includes career goal and skills |
| `test_prompt_contains_resources` | Unit | Retrieved resources appear in prompt |
| `test_search_resources_returns_empty_on_failure` | Unit | ChromaDB failure returns `[]` gracefully |
| `test_generate_learning_path_success` | Integration | Full workflow with mocked Gemini + DB |
| `test_generate_learning_path_gemini_timeout` | Integration | Gemini timeout raises `ValueError` |
| `test_delete_learning_path_not_found` | Unit | CRUD returns `False` for missing record |

#### Agent 4 Tests (`test_job_matching.py`)

| Test | Type | What it verifies |
|------|------|-----------------|
| `test_request_rejects_empty_goal` | Unit | Pydantic rejects blank career_goal |
| `test_request_rejects_empty_skills` | Unit | Pydantic rejects empty skills list |
| `test_valid_request` | Unit | Valid input passes schema validation |
| `test_perfect_skill_match` | Unit | 100% skill overlap scores > 80 |
| `test_partial_skill_match` | Unit | Partial overlap scores correctly, missing skills identified |
| `test_location_mismatch_lowers_score` | Unit | Remote preference penalizes on-site jobs |
| `test_rank_jobs_returns_top_n` | Unit | Returns exactly top 10, sorted descending |
| `test_rank_jobs_fewer_than_top_n` | Unit | Handles fewer jobs than requested top N |
| `test_prompt_contains_career_goal` | Unit | Prompt includes career goal and skills |
| `test_fetch_all_jobs_handles_provider_failure` | Integration | One failing provider returns empty, not exception |
| `test_fetch_all_jobs_deduplicates` | Integration | Duplicate jobs from multiple providers merged to one |
| `test_match_jobs_success` | Integration | Full workflow with mocked APIs + Gemini + DB |
| `test_match_jobs_no_jobs_found` | Integration | Empty job results raise `ValueError` |

---

## Error Handling

Both agents handle all failure modes gracefully:

| Error | Agent | Handling |
|-------|-------|---------|
| Empty `career_goal` | 3, 4 | Pydantic `field_validator` → `422 Unprocessable Entity` |
| Empty `missing_skills` / `skills` | 3, 4 | Pydantic `field_validator` → `422 Unprocessable Entity` |
| ChromaDB unavailable | 3 | Returns `[]`, Gemini uses its own knowledge |
| Gemini timeout / error | 3 | `ValueError` propagated → `422` response |
| Gemini timeout / error | 4 | Non-fatal — falls back to score-only results |
| Gemini returns invalid JSON | 3, 4 | `json.JSONDecodeError` caught → `ValueError` |
| Job API timeout | 4 | tenacity retries 3× then skips that provider |
| All job APIs fail / return empty | 4 | `ValueError("No jobs found")` → `422` response |
| Database failure | 3, 4 | SQLAlchemy exception propagates → `500` response |
| Record not found (GET/DELETE) | 3, 4 | `404 Not Found` |
| Invalid JSON body | 3, 4 | FastAPI/Pydantic → `422 Unprocessable Entity` |

---

## Design Principles

### Clean Architecture
Each agent is split into distinct layers with single responsibilities:
- `router.py` — HTTP concerns only (request/response, status codes)
- `service.py` — Business logic and workflow orchestration
- `crud.py` — Data access only (no business logic)
- `schemas.py` — Data contracts (no logic)
- `models.py` — Database structure (no logic)

### SOLID Principles
- **Single Responsibility** — each file has one job
- **Open/Closed** — new job providers can be added to `api_clients.py` without changing `service.py`
- **Dependency Inversion** — database sessions injected via FastAPI `Depends(get_db)`

### Resilience
- ChromaDB failure never crashes the learning path agent
- Individual job API failures never block other providers
- Gemini analysis failure in job matching is non-fatal — algorithmic scores are always returned

### Testability
- LangGraph nodes are pure functions — testable without the graph
- `ranking.py` has zero I/O — fully unit-testable
- All external dependencies (Gemini, DB, APIs) are mockable via `unittest.mock.patch`
