# PrepFaster - Technical Architecture & System Design Document

## 1. Executive Summary & Vision
**PrepFaster** (*Learn. Practise. Evaluate. Achieve.*) is a UCEED-focused study guide and practice platform.

The platform bridges the gap between scattered study materials, unstructured video tutorials, unreliable practice sets, and poor exam simulations by offering a unified, AI-augmented pedagogical ecosystem.

Sections 2, 5 and 6 include target design goals that are not all implemented. The technology stack and security sections below describe the current runtime; use the README for deployment instructions.

---

## 2. Requirements & Domain Analysis

### 2.1 Examination Domain Nuances
1. **UCEED Examination Nuances**:
   - **Part A (Computer-Based Test, 2 hours, 200 marks)**:
     - **Section 1: NAT (Numerical Answer Type)**: Real numbers, integers, or decimals entered via virtual keypad; no negative marking (+4 for correct, 0 for wrong/unattempted).
     - **Section 2: MSQ (Multiple Select Questions)**: One or more correct options out of four (+4 for all correct, partial marking rules for subsets without wrong options, -1 for any wrong option selected).
     - **Section 3: MCQ (Multiple Choice Questions)**: Single correct option (+3 for correct, -0.71 for incorrect).
   - **Part B (1 hour, 100 marks)**:
     - One sketching question and one design-aptitude question, worth 50 marks each.
     - PrepFaster uses practice rubrics for self-review; it does not claim to reproduce official examiner scoring.

### 2.2 System Non-Functional Requirements
- **Data Isolation & Privacy**: Single-student private deployment initially, with strict database row-level ownership and role-based policies (`admin`, `student`) so multi-tenancy can be enabled without schema rewrites.
- **Resilience & State Recovery**: High-fidelity exam simulation must survive power outages, browser crashes, and momentary network disconnects via local storage backup and a 10-second backend heartbeat sync.
- **Extensibility**: Examination patterns, scoring algorithms, and question types must be data-driven and versioned, not hardcoded into code logic.
- **Modularity in AI**: The RAG subsystem must decouple the document ingestion, embedding generation, vector store, and LLM synthesis behind clean interfaces so providers (Gemini, OpenAI, HuggingFace, local Ollama) can be swapped via configuration.

---

## 3. Technology Stack Specification

| Component | Technology | Rationale |
|---|---|---|
| **Frontend Framework** | React 18+ with TypeScript | Robust type safety, ecosystem maturity, and rich component ecosystem. |
| **Build & Tooling** | Vite | Lightning-fast HMR, optimized production tree-shaking, native ES modules. |
| **Styling & Design Tokens** | Tailwind CSS + Custom Design System | Rapid UI development with custom soft lavender/purple palette, slate neutrals, and micro-interactions. |
| **Routing** | React Router v6 | Declarative routing with protected route guards and layout nesting. |
| **Icons & Visuals** | Lucide React | Modern, lightweight, customizable SVG icon set. |
| **Data Visualization** | Recharts | Declarative SVG charting for performance trajectories, radars, and score graphs. |
| **HTTP Client** | Axios | API client with bearer-token authentication. |
| **Math & Markdown Rendering** | KaTeX + react-markdown | Formats complex design formulas, geometric notations, and formatted learning notes. |
| **Backend Framework** | Python / FastAPI and a custom threaded HTTP server | FastAPI provides the separate API mode; `backend/run_server.py` serves the API and built frontend together for the unified deployment. |
| **Validation & Serialization** | Pydantic request models and Python validation | FastAPI payload validation plus explicit validation in account and service functions. |
| **Database Access** | Python `sqlite3` | Direct parameterized SQL; the application does not currently use an ORM. |
| **Schema Initialization** | Idempotent SQLite `CREATE TABLE IF NOT EXISTS` statements | `init_db()` initializes the runtime schema; there is no Alembic migration workflow. |
| **Primary Database** | SQLite | Use a persistent database file and one application instance; see the README deployment notes. |
| **Knowledge Retrieval** | In-process token-hash vectors and cosine similarity | 64-dimensional vectors are stored as JSON text in SQLite; this is not a `pgvector` integration. |
| **Authentication** | Custom HS256 JWT and PBKDF2-HMAC-SHA256 password hashing | Bearer tokens use the configured expiration (24 hours by default); no refresh-token flow is implemented. |
| **AI & RAG Pipeline** | Custom SQLite-backed retrieval with optional Gemini API | The app retrieves stored UCEED chunks and uses Gemini when configured, with a built-in fallback response. |
| **Video Resources** | Topic resource links and YouTube search links | Lessons direct students to external resources; the runtime does not integrate with the YouTube Data API. |
| **Unified Deployment** | Python threaded server and built Vite frontend | `backend/run_server.py` serves the frontend and API on the host-provided `PORT`; persistent storage is required for SQLite. |

---

## 4. System Architecture Diagram

```mermaid
flowchart TD
    subgraph Client["Client Tier (React + Vite + TypeScript)"]
        UI_DASH["Student Dashboard"]
        UI_UCEED["UCEED Learning Module"]
        UI_HUB["Learning Hub & Videos"]
        UI_PRAC["Practice Arena"]
        UI_EXAM["Mock Test Engine (High-Fidelity)"]
        UI_AI["AI Mentor Chatbot"]
        UI_PLAN["Study Planner & Analytics"]
        UI_ADMIN["Admin CMS & Operations"]
    end

    subgraph Security["API Gateway & Security Layer"]
        CORS["CORS & Rate Limiter"]
        AUTH_GUARD["JWT Auth & Role Guard"]
    end

    subgraph Backend["Application Server Tier (FastAPI Async)"]
        ROUTER_AUTH["Auth & User Router"]
        ROUTER_SYLLABUS["Syllabus & Learning Router"]
        ROUTER_PRACTICE["Practice Engine Router"]
        ROUTER_EXAM["Mock Test & Attempt Router"]
        ROUTER_AI["RAG & AI Mentor Router"]
        ROUTER_PLAN["Planner & Analytics Router"]
        ROUTER_ADMIN["Admin Operations Router"]

        SVC_EXAM["Marking & Evaluation Service"]
        SVC_RAG["RAG Ingestion & Query Service"]
        SVC_ANALYTICS["Analytics Computation Service"]
    end

    subgraph Data["Persistence Tier"]
        SQLITE[(SQLite Database)]
        EMBEDDINGS["JSON embedding vectors"]
    end

    subgraph External["External APIs & Services"]
        LLM_SVC["LLM Provider (Google Gemini / OpenAI)"]
        YT_API["YouTube Data API v3"]
    end

    Client -->|HTTPS / REST API| Security
    Security --> Backend
    Backend --> Data
    ROUTER_EXAM --> SVC_EXAM
    ROUTER_AI --> SVC_RAG
    ROUTER_PLAN --> SVC_ANALYTICS
    SVC_RAG <--> SQLITE
    SQLITE --> EMBEDDINGS
    SVC_RAG <--> LLM_SVC
```

---

## 5. High-Fidelity Mock Test Engine Architecture

### 5.1 Architecture Overview
A real exam simulation cannot be a trivial form submission. The Mock Test Engine operates as an isolated, distraction-free runtime environment with:
1. **Server-Authoritative Clock**:
   - The server assigns an `attempt_id` and records `start_time` and `duration_seconds`.
   - On every heartbeat (every 15s), the client synchronizes its countdown with `server_remaining_seconds = duration_seconds - (now - start_time)`. Clock tampering in browser devtools cannot artificially extend test duration.
2. **Dual-Layer Auto-Save**:
   - Layer 1: Client `localStorage` / `IndexedDB` updates synchronously on any radio button click, checkbox change, or numerical entry.
   - Layer 2: A debounced API call (`POST /api/test-attempts/{id}/heartbeat-save`) flushes answers to the PostgreSQL database every 10 seconds and immediately upon question navigation (`Next`, `Previous`, `Save & Next`).
3. **Session Recovery**:
   - If the student closes the tab or refreshes, `GET /api/test-attempts/{id}/resume` fetches the active attempt, restores question palette states, re-hydrates answers, and synchronizes the remaining timer.
4. **Question Palette State Machine**:
   - State 0: **Not Visited** (Gray `#9CA3AF`)
   - State 1: **Not Answered** (Red/Orange `#EF4444`)
   - State 2: **Answered** (Emerald Green `#10B981`)
   - State 3: **Marked for Review** (Royal Purple `#8B5CF6`)
   - State 4: **Answered and Marked for Review** (Royal Purple with Green Indicator)

### 5.2 Scoring & Evaluation Strategy Engine
Different exams and pattern versions demand dynamic scoring rules:
- **NAT Scorer**: Tolerates float formatting (e.g. `12.5` vs `12.50` within defined epsilon bounds).
- **MSQ Scorer**:
  - Full marks ($+4$) if all correct options are selected and no wrong option is selected.
  - Partial marks ($+3$ for 3 correct out of 4, $+2$ for 2 correct out of 3 or 4, $+1$ for 1 correct out of 2 or more) if no wrong option is selected.
  - Negative marks ($-1$) if ANY incorrect option is chosen.
- **MCQ Scorer**: $+3$ for correct, $-0.71$ (or $-0.25$) for wrong.
- **Subjective Rubric Scorer**: Structured rubric evaluation criteria (Composition 20%, Perspective 30%, Proportions 25%, Detailing & Shading 25%).

---

## 6. RAG (Retrieval-Augmented Generation) Architecture

```mermaid
sequenceDiagram
    autonumber
    actor Admin
    actor Student
    participant Ingestion as Ingestion Pipeline
    participant VectorDB as PostgreSQL (pgvector)
    participant FastAPI as RAG Query Service
    participant LLM as LLM API (Gemini/OpenAI)

    Note over Admin,VectorDB: Phase A: Knowledge Base Ingestion
    Admin->>Ingestion: Upload Official Notes/Syllabus PDF
    Ingestion->>Ingestion: Extract Text & Clean Formatting
    Ingestion->>Ingestion: Semantic Chunking (500 tokens, 100 overlap)
    Ingestion->>Ingestion: Generate Vector Embeddings (HuggingFace/Gemini)
    Ingestion->>VectorDB: Store Chunks + Metadata (exam, topic, subject)

    Note over Student,LLM: Phase B: Context-Grounded Tutoring
    Student->>FastAPI: Ask: "Explain 2-point perspective for UCEED Part B"
    FastAPI->>VectorDB: Semantic Similarity Search (filtered by exam=UCEED)
    VectorDB-->>FastAPI: Top K Chunks (with similarity score & source citations)
    FastAPI->>FastAPI: Assemble System Prompt (Strict Grounding Rules + Context Chunks)
    FastAPI->>LLM: Prompt + Student History + Retrieved Knowledge
    LLM-->>FastAPI: Grounded Pedagogical Explanation + Citations
    FastAPI-->>Student: Render Response + Interactive Citation Cards + Practice Shortcuts
```

### 6.1 Guardrails & Anti-Hallucination Policy
1. **Explicit Grounding**: The system prompt instructs the model:
   > "You are the PrepFaster UCEED Mentor. Base factual claims about dates and official exam rules on verified context; otherwise direct the student to the official UCEED website."
2. **Metadata Filtering**: Vector queries are restricted to UCEED study content.
3. **Traceable Citations**: Every retrieved chunk retains `document_title`, `page_number`, and `section_header`. The chat UI displays clickable reference badges so students can inspect the exact source text.

---

## 7. Security & Isolation Model
1. **Authentication**: Stateless JWT with HMAC-SHA256 signature.
2. **Password Policy**: New passwords use salted PBKDF2-HMAC-SHA256 hashes; legacy demo hashes are verified and upgraded on successful login.
3. **Role-Based Access Control (RBAC)**:
   - API routes verify bearer tokens; admin endpoints verify the authenticated user's role.
   - Frontend route guards are supplementary and are not the API security boundary.
4. **Student Account Creation**: Public registration creates student-role accounts only, validates email/name/password, and is limited by client IP. The limiter stores an HMAC digest rather than a raw IP address. Email ownership verification is not implemented.
5. **Database**: SQLite uses parameterized SQL, foreign keys, WAL mode and a busy timeout. `PREPFASTER_DB_PATH` can point to a persistent mounted volume; use a single app instance with SQLite.
6. **Production Configuration**: `APP_ENV=production` requires a private secret key of at least 32 characters and rejects demo-user seeding. Use `BOOTSTRAP_ADMIN_EMAIL` and `BOOTSTRAP_ADMIN_PASSWORD` to create the initial administrator.
