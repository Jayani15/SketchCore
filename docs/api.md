# PrepFaster - Backend REST API Specification

## 1. Global API Standards

- **Base URL**: `/api`
- **Protocol**: HTTPS (TLS 1.3)
- **Data Exchange Format**: JSON (`application/json`)
- **Authentication**: Bearer JWT token passed in `Authorization: Bearer <token>` header
- **Standard Success Response**:
  ```json
  {
    "success": true,
    "data": { ... },
    "message": "Optional contextual message",
    "timestamp": "2026-11-20T18:50:00Z"
  }
  ```
- **Standard Error Response**:
  ```json
  {
    "success": false,
    "error": {
      "code": "RESOURCE_NOT_FOUND",
      "message": "Topic with specified id does not exist",
      "details": []
    },
    "timestamp": "2026-11-20T18:50:00Z"
  }
  ```

---

## 2. API Router Catalog

### 2.1 Authentication & User Management (`/api/auth`, `/api/admin/users`)
| Method | Endpoint | Access | Description |
|---|---|---|---|
| `POST` | `/api/auth/register` | Public, when enabled | Creates a student account and returns a bearer token. Role is always `student`; registration attempts are rate-limited by client IP. |
| `POST` | `/api/auth/login` | Public | Authenticates credentials and returns a bearer token. |
| `GET` | `/api/auth/me` | Authenticated | Fetches the authenticated user's profile and role. |
| `POST` | `/api/admin/users` | Admin | Provisions a student account with validated credentials. |
| `GET` | `/api/admin/users` | Admin | Lists platform users. |

Public registration is controlled by `ALLOW_PUBLIC_REGISTRATION` (enabled by default); setting it to `false` disables `/api/auth/register`. Invalid input returns 422, duplicate email returns 409, and rate-limited requests return 429.

### 2.2 Examination & Syllabus (`/api/exams`, `/api/syllabus`, `/api/topics`)
| Method | Endpoint | Access | Description |
|---|---|---|---|
| `GET` | `/api/exams` | Authenticated | Lists the UCEED examination. |
| `GET` | `/api/exams/{code}/syllabus` | Authenticated | Hierarchical UCEED syllabus tree (Subjects -> Topics). |
| `GET` | `/api/topics/{id}` | Authenticated | Detailed topic lesson page (content markdown, study notes, formula sheets). |
| `POST` | `/api/topics/{id}/progress` | Authenticated | Marks topic as completed/in-progress; recalculates syllabus progress. |
| `POST` | `/api/admin/syllabus/exams` | Admin | Creates or updates an examination. |
| `POST` | `/api/admin/syllabus/subjects` | Admin | Creates or updates a subject. |
| `POST` | `/api/admin/syllabus/topics` | Admin | Creates or updates a topic with markdown content. |

### 2.3 Learning Hub & YouTube Video Library (`/api/learning`, `/api/videos`)
| Method | Endpoint | Access | Description |
|---|---|---|---|
| `GET` | `/api/learning/resources` | Authenticated | Filterable library of notes, PDFs, infographics. |
| `GET` | `/api/learning/resources/{id}` | Authenticated | Resource detail and signed download URL. |
| `GET` | `/api/videos` | Authenticated | Curated YouTube video catalog filterable by exam, topic, difficulty. |
| `POST` | `/api/videos/{id}/progress` | Authenticated | Records watch seconds and marks video completed. |
| `POST` | `/api/admin/videos` | Admin | Ingests a new YouTube tutorial (fetches or accepts title, channel, duration). |

### 2.4 Practice Arena (`/api/practice`, `/api/questions`)
| Method | Endpoint | Access | Description |
|---|---|---|---|
| `GET` | `/api/practice/filter-options` | Authenticated | Returns available subjects, topics, question types, and counts. |
| `POST` | `/api/practice/sessions` | Authenticated | Generates a practice set tailored to user filters (topic, difficulty, count). |
| `POST` | `/api/practice/verify-answer` | Authenticated | Immediate evaluation of an answer with step-by-step explanation. |
| `GET` | `/api/practice/incorrect-notebook` | Authenticated | Retrieves past incorrect questions for targeted revision. |
| `POST` | `/api/admin/questions` | Admin | Authors a single question with options, images, and explanation. |
| `POST` | `/api/admin/questions/bulk` | Admin | Bulk imports questions from JSON/CSV. |

### 2.5 Mock Test Engine (`/api/mock-tests`, `/api/test-attempts`)
| Method | Endpoint | Access | Description |
|---|---|---|---|
| `GET` | `/api/mock-tests` | Authenticated | UCEED full-length practice papers, with sequential availability and a 3-day cooldown after each completed paper. |
| `GET` | `/api/mock-tests/{id}` | Authenticated | Test overview, pattern details, instructions. |
| `POST` | `/api/mock-tests/{id}/start` | Authenticated | Initializes a `TestAttempt`; locks server timestamp; returns questions and palette. |
| `GET` | `/api/test-attempts/{id}/resume` | Authenticated | Resumes in-progress test attempt; restores palette state and remaining seconds. |
| `POST` | `/api/test-attempts/{id}/heartbeat-save` | Authenticated | Debounced endpoint saving current palette states and answers. |
| `POST` | `/api/test-attempts/{id}/submit` | Authenticated | Submits attempt, validates server time, executes scoring algorithm. |
| `GET` | `/api/test-attempts/{id}/results` | Authenticated | Complete scorecard: section scores, accuracy, time breakdown, full solutions. |
| `POST` | `/api/admin/mock-tests` | Admin | Configures a new mock test linked to an examination pattern. |

### 2.6 AI Mentor & Knowledge Base (`/api/ai/chat`, `/api/ai/ingestion`)
| Method | Endpoint | Access | Description |
|---|---|---|---|
| `GET` | `/api/ai/conversations` | Authenticated | Lists previous chat conversation sessions for the student. |
| `POST` | `/api/ai/conversations` | Authenticated | Creates a new mentor conversation session. |
| `POST` | `/api/ai/conversations/{id}/messages` | Authenticated | Sends question; performs RAG retrieval, invokes LLM, returns streaming/complete response with citations. |
| `POST` | `/api/admin/ai/ingest` | Admin | Uploads PDF/text document; triggers chunking and embedding storage. |
| `GET` | `/api/admin/ai/documents` | Admin | Lists indexed knowledge base documents and chunk statuses. |

### 2.7 Study Planner & Analytics (`/api/planner`, `/api/analytics`)
| Method | Endpoint | Access | Description |
|---|---|---|---|
| `GET` | `/api/planner` | Authenticated | Retrieves active study plan, daily targets, and session checklists. |
| `POST` | `/api/planner/generate` | Authenticated | Generates an intelligent study plan based on exam date and weak areas. |
| `PATCH` | `/api/planner/sessions/{id}` | Authenticated | Updates study session status (completed, rescheduled). |
| `GET` | `/api/analytics/dashboard` | Authenticated | Comprehensive dashboard statistics (streak, solved, mock average, readiness). |
| `GET` | `/api/analytics/performance-matrix`| Authenticated | Topic-wise accuracy, speed metrics, weak/strong categorization. |
| `GET` | `/api/bookmarks` | Authenticated | Lists all bookmarked questions, notes, and videos. |
| `POST` | `/api/bookmarks/toggle` | Authenticated | Adds or removes item from bookmarks. |
