# PrepFaster - Database Architecture & Schema Specification

## 1. Overview
The current application runtime uses SQLite through Python's `sqlite3` module. The PostgreSQL/`pgvector` schema below is a target design and is not the active database implementation.
For deployment, set `PREPFASTER_DB_PATH` to a file on persistent storage. The current SQLite runtime should run as a single application instance.

---

## 2. Entity-Relationship (ER) Diagram

```mermaid
erDiagram
    USERS ||--o{ TEST_ATTEMPTS : attempts
    USERS ||--o{ TOPIC_PROGRESS : tracks
    USERS ||--o{ BOOKMARKS : saves
    USERS ||--o{ STUDY_PLANS : owns
    USERS ||--o{ CHAT_CONVERSATIONS : engages
    USERS ||--o{ PRACTICE_SESSIONS : takes
    USERS ||--o{ VIDEO_WATCH_PROGRESS : logs

    EXAMINATIONS ||--|{ EXAMINATION_PATTERNS : defines
    EXAMINATIONS ||--|{ SUBJECTS : categorizes
    SUBJECTS ||--|{ TOPICS : contains
    TOPICS ||--o{ SUBTOPICS : subdivides
    TOPICS ||--o{ LEARNING_RESOURCES : includes
    TOPICS ||--o{ VIDEOS : curates
    TOPICS ||--o{ QUESTIONS : maps
    TOPICS ||--o{ TOPIC_PROGRESS : records

    EXAMINATION_PATTERNS ||--|{ MOCK_TESTS : configures
    MOCK_TESTS ||--|{ MOCK_TEST_SECTIONS : divides
    MOCK_TEST_SECTIONS ||--|{ MOCK_TEST_QUESTIONS : links
    QUESTIONS ||--o{ MOCK_TEST_QUESTIONS : provides
    QUESTIONS ||--|{ QUESTION_OPTIONS : offers
    QUESTIONS ||--o{ QUESTION_IMAGES : displays

    MOCK_TESTS ||--o{ TEST_ATTEMPTS : instances
    TEST_ATTEMPTS ||--|{ STUDENT_ANSWERS : captures

    STUDY_PLANS ||--|{ STUDY_SESSIONS : schedules
    STUDY_SESSIONS ||--o{ DAILY_GOALS : targets

    CHAT_CONVERSATIONS ||--|{ CHAT_MESSAGES : records
    DOCUMENTS ||--|{ DOCUMENT_CHUNKS : splits

    USERS {
        uuid id PK
        string email UK
        string hashed_password
        string full_name
        string role "admin | student"
        boolean is_active
        datetime created_at
        datetime last_login_at
    }

    EXAMINATIONS {
        uuid id PK
        string code UK "UCEED"
        string title
        text description
        boolean is_active
    }

    EXAMINATION_PATTERNS {
        uuid id PK
        uuid exam_id FK
        string pattern_name "UCEED_2027"
        integer total_duration_minutes
        decimal total_marks
        jsonb section_rules
        boolean is_default
    }

    SUBJECTS {
        uuid id PK
        uuid exam_id FK
        string name
        string slug
        integer order_index
    }

    TOPICS {
        uuid id PK
        uuid subject_id FK
        string title
        string slug
        text summary
        text content_markdown
        integer order_index
        string difficulty "Beginner | Intermediate | Advanced"
    }

    QUESTIONS {
        uuid id PK
        uuid topic_id FK
        string question_type "NAT | MSQ | MCQ | SUBJECTIVE"
        text statement
        jsonb metadata
        decimal marks_positive
        decimal marks_negative
        text explanation
        string difficulty "Easy | Medium | Hard"
        boolean is_pyq
        integer pyq_year
        boolean is_verified
    }

    QUESTION_OPTIONS {
        uuid id PK
        uuid question_id FK
        string option_identifier "A | B | C | D"
        text option_text
        boolean is_correct
        integer order_index
    }

    MOCK_TESTS {
        uuid id PK
        uuid exam_id FK
        uuid pattern_id FK
        string title
        text instructions
        integer duration_minutes
        decimal total_marks
        boolean is_published
        datetime created_at
    }

    TEST_ATTEMPTS {
        uuid id PK
        uuid user_id FK
        uuid mock_test_id FK
        datetime started_at
        datetime submitted_at
        integer time_spent_seconds
        decimal total_score
        string status "IN_PROGRESS | COMPLETED | ABANDONED"
        jsonb section_scores
    }

    STUDENT_ANSWERS {
        uuid id PK
        uuid attempt_id FK
        uuid question_id FK
        jsonb selected_option_ids
        string numerical_answer
        text subjective_answer_text
        string subjective_image_url
        string status "NOT_VISITED | NOT_ANSWERED | ANSWERED | MARKED_FOR_REVIEW | ANSWERED_AND_MARKED"
        decimal marks_awarded
        boolean is_evaluated
        integer time_spent_seconds
    }

    DOCUMENTS {
        uuid id PK
        string title
        string document_type "SYLLABUS | OFFICIAL_GUIDE | PYQ | LECTURE_NOTE"
        string file_path
        jsonb metadata
        boolean is_processed
    }

    DOCUMENT_CHUNKS {
        uuid id PK
        uuid document_id FK
        text content
        integer chunk_index
        vector embedding "1536 or 384 dimensions"
        jsonb metadata
    }
```

---

## 3. Data Dictionary & Table Specifications

### 3.1 Core Users & Security
- **`users`**:
  - `id` (UUID, Primary Key, default `gen_random_uuid()`)
  - `email` (VARCHAR(255), Unique, Indexed, Not Null)
  - `hashed_password` (VARCHAR(255), Not Null)
  - `full_name` (VARCHAR(150), Not Null)
  - `role` (VARCHAR(20), Not Null, Default `'student'`, Check: `role IN ('admin', 'student')`)
  - `is_active` (BOOLEAN, Default `TRUE`)
  - `avatar_url` (VARCHAR(500), Nullable)
  - `created_at` (TIMESTAMP WITH TIME ZONE, Default `now()`)
  - `updated_at` (TIMESTAMP WITH TIME ZONE, Default `now()`)

- **`registration_attempts`** (active SQLite implementation):
  - `id` (INTEGER, auto-increment primary key)
  - `address_digest` (TEXT, HMAC-SHA256 digest of the client IP; raw IP is not stored)
  - `created_at` (TIMESTAMP, Default `CURRENT_TIMESTAMP`)
  - Composite index on `(address_digest, created_at)` for the sign-up rate limiter.

### 3.2 Syllabus & Hierarchy
- **`examinations`**:
  - `id` (UUID, PK)
  - `code` (VARCHAR(30), Unique: `'UCEED'`)
  - `name` (VARCHAR(150), Not Null)
  - `description` (TEXT)
  - `official_website_url` (VARCHAR(255))
  - `created_at` (TIMESTAMP WITH TIME ZONE)

- **`examination_patterns`**:
  - `id` (UUID, PK)
  - `examination_id` (UUID, FK -> `examinations.id` ON DELETE CASCADE)
  - `pattern_name` (VARCHAR(100), e.g. `'UCEED 2024-2026 Pattern'`)
  - `total_duration_minutes` (INTEGER, e.g. `180`)
  - `total_marks` (NUMERIC(6, 2), e.g. `300.00`)
  - `pattern_config` (JSONB: contains section definitions, negative marking ratios, MSQ partial marking rules)
  - `is_default` (BOOLEAN, Default `FALSE`)

- **`subjects`**:
  - `id` (UUID, PK)
  - `examination_id` (UUID, FK -> `examinations.id` ON DELETE CASCADE)
  - `name` (VARCHAR(150), Not Null)
  - `slug` (VARCHAR(150), Not Null)
  - `order_index` (INTEGER, Default `0`)

- **`topics`**:
  - `id` (UUID, PK)
  - `subject_id` (UUID, FK -> `subjects.id` ON DELETE CASCADE)
  - `title` (VARCHAR(200), Not Null)
  - `slug` (VARCHAR(200), Not Null)
  - `summary` (TEXT)
  - `content_markdown` (TEXT)
  - `difficulty_level` (VARCHAR(20), Default `'Intermediate'`)
  - `estimated_study_minutes` (INTEGER, Default `45`)
  - `order_index` (INTEGER, Default `0`)
  - `is_published` (BOOLEAN, Default `TRUE`)

### 3.3 Learning Resources & Video Library
- **`learning_resources`**:
  - `id` (UUID, PK)
  - `topic_id` (UUID, FK -> `topics.id` ON DELETE CASCADE)
  - `title` (VARCHAR(200), Not Null)
  - `resource_type` (VARCHAR(30): `'ARTICLE'`, `'PDF_NOTE'`, `'FORMULA_SHEET'`, `'IMAGE_INFOGRAPHIC'`)
  - `file_url` (VARCHAR(500), Nullable)
  - `content_text` (TEXT, Nullable)
  - `is_downloadable` (BOOLEAN, Default `TRUE`)

- **`videos`**:
  - `id` (UUID, PK)
  - `topic_id` (UUID, FK -> `topics.id` ON DELETE CASCADE)
  - `youtube_video_id` (VARCHAR(50), Not Null, Indexed)
  - `title` (VARCHAR(255), Not Null)
  - `channel_name` (VARCHAR(150), Not Null)
  - `thumbnail_url` (VARCHAR(500))
  - `duration_seconds` (INTEGER, Not Null)
  - `description` (TEXT)
  - `order_index` (INTEGER, Default `0`)
  - `is_admin_verified` (BOOLEAN, Default `TRUE`)

- **`video_watch_progress`**:
  - `id` (UUID, PK)
  - `user_id` (UUID, FK -> `users.id` ON DELETE CASCADE)
  - `video_id` (UUID, FK -> `videos.id` ON DELETE CASCADE)
  - `seconds_watched` (INTEGER, Default `0`)
  - `is_completed` (BOOLEAN, Default `FALSE`)
  - `last_watched_at` (TIMESTAMP WITH TIME ZONE, Default `now()`)
  - *Constraint*: `UNIQUE(user_id, video_id)`

### 3.4 Question Bank & Practice Arena
- **`questions`**:
  - `id` (UUID, PK)
  - `topic_id` (UUID, FK -> `topics.id` ON DELETE SET NULL)
  - `question_type` (VARCHAR(20), Not Null: `'NAT'`, `'MSQ'`, `'MCQ'`, `'SUBJECTIVE'`)
  - `statement` (TEXT, Not Null)
  - `correct_answer` (TEXT, Nullable; for NAT answers)
  - `explanation` (TEXT)
  - `marks_positive` (NUMERIC(5, 2), Default `3.00`)
  - `marks_negative` (NUMERIC(5, 2), Default `0.00`)
  - `difficulty` (VARCHAR(20), Default `'Medium'`)
  - `is_pyq` (BOOLEAN, Default `FALSE`)
  - `pyq_year` (INTEGER, Nullable)
  - `is_verified` (BOOLEAN, Default `TRUE`)
  - `created_at` (TIMESTAMP WITH TIME ZONE, Default `now()`)

- **`question_options`**:
  - `id` (UUID, PK)
  - `question_id` (UUID, FK -> `questions.id` ON DELETE CASCADE)
  - `option_letter` (VARCHAR(2), Not Null: `'A'`, `'B'`, `'C'`, `'D'`)
  - `option_text` (TEXT, Not Null)
  - `is_correct` (BOOLEAN, Not Null, Default `FALSE`)
  - `order_index` (INTEGER, Default `0`)

### 3.5 High-Fidelity Mock Test Engine
- **`mock_tests`**:
  - `id` (UUID, PK)
  - `examination_id` (UUID, FK -> `examinations.id` ON DELETE CASCADE)
  - `pattern_id` (UUID, FK -> `examination_patterns.id` ON DELETE RESTRICT)
  - `title` (VARCHAR(200), Not Null)
  - `description` (TEXT)
  - `instructions` (TEXT)
  - `duration_minutes` (INTEGER, Not Null)
  - `total_marks` (NUMERIC(6, 2), Not Null)
  - `is_published` (BOOLEAN, Default `FALSE`)

- **`mock_test_sections`**:
  - `id` (UUID, PK)
  - `mock_test_id` (UUID, FK -> `mock_tests.id` ON DELETE CASCADE)
  - `name` (VARCHAR(100), e.g. `'Section 1: NAT'`, `'Section 2: MSQ'`)
  - `duration_minutes` (INTEGER, Nullable: if section has dedicated timer)
  - `order_index` (INTEGER, Default `0`)

- **`mock_test_questions`**:
  - `id` (UUID, PK)
  - `mock_test_section_id` (UUID, FK -> `mock_test_sections.id` ON DELETE CASCADE)
  - `question_id` (UUID, FK -> `questions.id` ON DELETE CASCADE)
  - `question_order` (INTEGER, Not Null)
  - `custom_marks_positive` (NUMERIC(5, 2), Nullable)
  - `custom_marks_negative` (NUMERIC(5, 2), Nullable)
  - *Constraint*: `UNIQUE(mock_test_section_id, question_id)`

- **`test_attempts`**:
  - `id` (UUID, PK)
  - `user_id` (UUID, FK -> `users.id` ON DELETE CASCADE)
  - `mock_test_id` (UUID, FK -> `mock_tests.id` ON DELETE CASCADE)
  - `started_at` (TIMESTAMP WITH TIME ZONE, Default `now()`)
  - `submitted_at` (TIMESTAMP WITH TIME ZONE, Nullable)
  - `status` (VARCHAR(30), Default `'IN_PROGRESS'`: `'IN_PROGRESS'`, `'COMPLETED'`, `'ABANDONED'`)
  - `total_score` (NUMERIC(6, 2), Default `0.00`)
  - `accuracy_percentage` (NUMERIC(5, 2), Default `0.00`)
  - `time_spent_seconds` (INTEGER, Default `0`)
  - `section_breakdown` (JSONB: sectional scores, accuracies)

- **`student_answers`**:
  - `id` (UUID, PK)
  - `attempt_id` (UUID, FK -> `test_attempts.id` ON DELETE CASCADE)
  - `question_id` (UUID, FK -> `questions.id` ON DELETE CASCADE)
  - `status` (VARCHAR(30), Default `'NOT_VISITED'`: `'NOT_VISITED'`, `'NOT_ANSWERED'`, `'ANSWERED'`, `'MARKED_FOR_REVIEW'`, `'ANSWERED_AND_MARKED'`)
  - `selected_options` (UUID[], Nullable: array of `question_options.id`)
  - `numerical_value` (VARCHAR(50), Nullable: for NAT)
  - `subjective_text` (TEXT, Nullable)
  - `subjective_image_path` (VARCHAR(500), Nullable)
  - `time_spent_seconds` (INTEGER, Default `0`)
  - `marks_obtained` (NUMERIC(5, 2), Default `0.00`)
  - `is_evaluated` (BOOLEAN, Default `FALSE`)
  - *Constraint*: `UNIQUE(attempt_id, question_id)`

### 3.6 RAG & AI Vector Store
- **`documents`**:
  - `id` (UUID, PK)
  - `title` (VARCHAR(255), Not Null)
  - `examination_id` (UUID, FK -> `examinations.id` ON DELETE SET NULL)
  - `document_type` (VARCHAR(50): `'OFFICIAL_SYLLABUS'`, `'THEORY_NOTE'`, `'PYQ_ANALYSIS'`)
  - `source_filename` (VARCHAR(255))
  - `file_path` (VARCHAR(500))
  - `total_chunks` (INTEGER, Default `0`)
  - `created_at` (TIMESTAMP WITH TIME ZONE, Default `now()`)

- **`document_chunks`**:
  - `id` (UUID, PK)
  - `document_id` (UUID, FK -> `documents.id` ON DELETE CASCADE)
  - `chunk_index` (INTEGER, Not Null)
  - `content` (TEXT, Not Null)
  - `embedding` (vector(384) or vector(768) or vector(1536), depending on model)
  - `metadata` (JSONB: `{ "page": 4, "section": "Spatial Reasoning", "exam": "UCEED" }`)

- **`chat_conversations`**:
  - `id` (UUID, PK)
  - `user_id` (UUID, FK -> `users.id` ON DELETE CASCADE)
  - `title` (VARCHAR(150), Default `'New Mentoring Session'`)
  - `created_at` (TIMESTAMP WITH TIME ZONE, Default `now()`)
  - `updated_at` (TIMESTAMP WITH TIME ZONE, Default `now()`)

- **`chat_messages`**:
  - `id` (UUID, PK)
  - `conversation_id` (UUID, FK -> `chat_conversations.id` ON DELETE CASCADE)
  - `sender` (VARCHAR(20), Not Null: `'user'`, `'mentor'`, `'system'`)
  - `content` (TEXT, Not Null)
  - `citations` (JSONB: array of source document titles, pages, and chunk references)
  - `created_at` (TIMESTAMP WITH TIME ZONE, Default `now()`)

---

## 4. Key Relational Indexes for Optimal Query Performance
```sql
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_topics_subject ON topics(subject_id);
CREATE INDEX idx_questions_topic ON questions(topic_id);
CREATE INDEX idx_student_answers_attempt ON student_answers(attempt_id);
CREATE INDEX idx_test_attempts_user ON test_attempts(user_id);
CREATE INDEX idx_video_watch_user ON video_watch_progress(user_id, video_id);
CREATE INDEX idx_document_chunks_document ON document_chunks(document_id);
-- HNSW Vector Index for fast approximate nearest neighbor search:
CREATE INDEX idx_document_chunks_embedding ON document_chunks USING hnsw (embedding vector_cosine_ops);
```
