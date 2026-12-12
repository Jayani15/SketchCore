# PrepFaster - Development Roadmap & Phase Implementation Plan

## 1. Phased Execution Matrix

```
[Phase 1: Foundation & Project Scaffolding]
  │
  ▼
[Phase 2: Authentication & RBAC]
  │
  ▼
[Phase 3: UCEED Examination & Syllabus Modules]
  │
  ▼
[Phase 4: Learning Hub & Curated YouTube Video Library]
  │
  ▼
[Phase 5: Practice Arena & Question Bank]
  │
  ▼
[Phase 6: High-Fidelity Mock Test Engine & Evaluation]
  │
  ▼
[Phase 7: AI Mentor & Context-Grounded RAG Subsystem]
  │
  ▼
[Phase 8: Study Planner & Telemetry Analytics Engine]
  │
  ▼
[Phase 9: Unified Admin Operations Portal]
  │
  ▼
[Phase 10: Production Optimization, Testing & Deployment]
```

---

## 2. Phase-by-Phase Breakdown

### Phase 1: Project Foundation & Scaffolding
- **Objective**: Establish the production-grade repository structure, setup FastAPI backend with async SQLAlchemy, Vite React TypeScript frontend with Tailwind CSS and the custom lavender design tokens, configure PostgreSQL connection and environment variables.
- **Key Deliverables**:
  - `backend/app` structured with `core/`, `api/`, `models/`, `schemas/`, `database/`.
  - `frontend/src` structured with `components/`, `layouts/`, `pages/`, `services/`, `types/`.
  - Database connectivity verification script.
  - Base responsive layout with collapsible sidebar, top navigation, and health-check API communication.
- **Verification Gate**: Frontend successfully boots on Vite dev server, renders the base shell, and displays backend health status fetched via Axios.

### Phase 2: Authentication & Role-Based Access Control
- **Objective**: Implement secure authentication flow with JWT tokens, PBKDF2 password hashing, student registration and user role discrimination (`admin` vs `student`).
- **Key Deliverables**:
  - `User` SQLAlchemy model and Alembic migration.
  - JWT creation and validation utilities (`python-jose`).
  - Auth endpoints (`/api/auth/register`, `/api/auth/login`, `/api/auth/me`).
  - React Auth Context with token management and protected route wrapper (`ProtectedRoute.tsx`).
  - Opt-in demo accounts for local development, self-registration for student accounts, and environment-configured bootstrap admin provisioning; public registration can be disabled through configuration.
- **Verification Gate**: Secure login works with JWT issued; protected routes reject unauthenticated requests; role guards prevent student accounts from accessing admin views.

### Phase 3: UCEED Examination & Syllabus Modules
- **Objective**: Model the UCEED 2027 syllabus and build topic-based learning pages.
- **Key Deliverables**:
  - Models: `Examination`, `Subject`, `Topic`, `Subtopic`, `TopicProgress`.
  - UCEED Part A syllabus areas and Part B drawing and design-aptitude areas.
  - Topic deep-dive page rendering Markdown content, diagrams, key takeaways, and "Mark as Completed" tracking.
- **Verification Gate**: Student can navigate through exams -> subjects -> topics; topic progress updates dynamically and calculates syllabus completion percentages.

### Phase 4: Learning Hub & YouTube Video Library
- **Objective**: Implement a centralized multi-format learning library and curated YouTube video repository with watch tracking.
- **Key Deliverables**:
  - Models: `LearningResource`, `Video`, `VideoWatchProgress`, `Bookmark`.
  - YouTube player component supporting responsive embeds and watch time synchronization.
  - Learning Hub filtering (by exam, resource type, difficulty).
  - Admin modal to curate and map YouTube tutorials to specific syllabus topics.
- **Verification Gate**: Videos can be played inside PrepFaster; watch progress persists; bookmarks can be toggled and viewed in the revision notebook.

### Phase 5: Practice Arena & Question Engine
- **Objective**: Build the standalone practice engine supporting NAT, MSQ, MCQ, and Subjective question formats.
- **Key Deliverables**:
  - Models: `Question`, `QuestionOption`, `QuestionImage`, `PracticeSession`.
  - Practice filter UI (exam, topic, difficulty, question type, count).
  - Practice runner with instant answer check, LaTeX math rendering, and step-by-step explanatory breakdowns.
  - "Incorrect Question Notebook" automatically logging wrong attempts for spaced revision.
- **Verification Gate**: Student can filter questions, submit answers, receive instant grading with correct feedback, and review incorrect questions in the revision drawer.

### Phase 6: High-Fidelity Mock Test Engine
- **Objective**: Deliver an original practice simulator following the current UCEED question counts, marks and time limits.
- **Key Deliverables**:
  - Models: `ExaminationPattern`, `MockTest`, `MockTestSection`, `MockTestQuestion`, `TestAttempt`, `StudentAnswer`.
  - UCEED 2027 Part A NAT/MSQ/MCQ and Part B sketching/design-aptitude scoring rules.
  - Distraction-free exam simulator UI:
    - Timed Part A and Part B sections.
    - 5-state question palette (Not Visited, Not Answered, Answered, Marked for Review, Answered & Marked for Review).
    - Periodic backend answer autosave.
    - Submission confirmation modal.
  - Post-test scorecard with sectional performance, time spent analysis, and complete solutions.
- **Verification Gate**: Two distinct 59-question practice papers follow the published UCEED 2027 structure; Part A marking is automated, Part B remains available for self-review, and the next paper unlocks three days after completion.

### Phase 7: AI Mentor & Context-Grounded RAG Subsystem
- **Objective**: Build an intelligent, context-grounded AI mentor with strict anti-hallucination guardrails and citations.
- **Key Deliverables**:
  - Knowledge Base ingestion pipeline: PDF/document parser, text chunking, vector embedding generation.
  - PostgreSQL `pgvector` integration for semantic similarity search.
  - Modular LLM adapter supporting Google Gemini API / OpenAI.
  - Anti-hallucination system prompt enforcing citations and graceful knowledge-boundary fallbacks.
  - Chat UI with conversation threads, typing indicators, markdown/math formatting, and clickable source reference badges.
- **Verification Gate**: Admin ingests a design PDF; student asks a question about that topic; AI mentor replies with factual answers citing the ingested document; hallucination guardrail triggers on out-of-domain questions.

### Phase 8: Study Planner & Telemetry Analytics Engine
- **Objective**: Create personalized study schedules and telemetry analytics visualizing student strengths and weaknesses.
- **Key Deliverables**:
  - Models: `StudyPlan`, `StudySession`, `DailyGoal`.
  - Dynamic study plan generator based on target exam date, hours available, and weak topics identified from test attempts.
  - Calendar and daily checklist views.
  - Comprehensive Analytics dashboard: Recharts-powered graphs for score trajectory, topic-wise accuracy radar, time management metrics, and actionable diagnostic feedback.
- **Verification Gate**: Study plan dynamically populates tasks; checklist updates progress; analytics dashboard computes true statistics from mock attempts and practice sessions.

### Phase 9: Unified Admin Operations Portal
- **Objective**: Empower administrators to manage users, syllabus, question banks, mock tests, and AI knowledge bases through a dedicated interface.
- **Key Deliverables**:
  - User management tab (provision student, view activity, toggle status).
  - Syllabus manager (add/edit exams, subjects, topics).
  - Question authoring & bulk upload tool.
  - Mock test builder with section and pattern configurator.
  - AI document ingestion manager with chunk inspect and re-indexing controls.
- **Verification Gate**: Admin can log in, author a new question, create a mock test, ingest a new PDF, and observe the updates live in the student portal.

### Phase 10: Production Optimization, Testing & Deployment
- **Objective**: Comprehensive end-to-end testing, security audits, containerized Docker deployment, and production hardening.
- **Key Deliverables**:
  - Backend pytest suite (Auth, Exam Engine, Scoring, RAG retrieval).
  - Frontend component and integration testing.
  - Docker Compose configuration for one-click deployment (`postgres`, `backend`, `frontend`).
  - Production readiness checklist (CORS, SSL, environment variables, rate limiting).
- **Verification Gate**: All automated tests pass; platform boots cleanly via `docker compose up`; end-to-end user journey verified.
