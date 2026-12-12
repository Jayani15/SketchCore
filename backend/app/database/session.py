import sqlite3
import os
import json
from contextlib import contextmanager
from app.core.config import settings

DEFAULT_DB_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "prepfaster.db")
DB_FILE = os.path.abspath(settings.PREPFASTER_DB_PATH or DEFAULT_DB_FILE)

def dict_factory(cursor, row):
    d = {}
    for idx, col in enumerate(cursor.description):
        d[col[0]] = row[idx]
    return d

def get_db_connection():
    os.makedirs(os.path.dirname(DB_FILE), exist_ok=True)
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    conn.row_factory = dict_factory
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA busy_timeout = 5000;")
    return conn

@contextmanager
def get_db():
    conn = get_db_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def init_db():
    """Initializes all database tables matching the PrepFaster ER schema."""
    with get_db() as conn:
        conn.execute("PRAGMA journal_mode = WAL;")
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            email TEXT UNIQUE NOT NULL,
            hashed_password TEXT NOT NULL,
            full_name TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'student',
            is_active INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_login_at TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS registration_attempts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            address_digest TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        CREATE INDEX IF NOT EXISTS idx_registration_attempts_address_created
            ON registration_attempts(address_digest, created_at);

        CREATE TABLE IF NOT EXISTS examinations (
            id TEXT PRIMARY KEY,
            code TEXT UNIQUE NOT NULL,
            title TEXT NOT NULL,
            description TEXT,
            official_website_url TEXT,
            is_active INTEGER DEFAULT 1
        );

        CREATE TABLE IF NOT EXISTS examination_patterns (
            id TEXT PRIMARY KEY,
            exam_id TEXT NOT NULL,
            pattern_name TEXT NOT NULL,
            total_duration_minutes INTEGER NOT NULL,
            total_marks REAL NOT NULL,
            section_rules TEXT,
            is_default INTEGER DEFAULT 0,
            FOREIGN KEY(exam_id) REFERENCES examinations(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS subjects (
            id TEXT PRIMARY KEY,
            exam_id TEXT NOT NULL,
            name TEXT NOT NULL,
            slug TEXT NOT NULL,
            order_index INTEGER DEFAULT 0,
            FOREIGN KEY(exam_id) REFERENCES examinations(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS topics (
            id TEXT PRIMARY KEY,
            subject_id TEXT NOT NULL,
            title TEXT NOT NULL,
            slug TEXT NOT NULL,
            summary TEXT,
            content_markdown TEXT,
            order_index INTEGER DEFAULT 0,
            difficulty TEXT DEFAULT 'Intermediate',
            estimated_study_minutes INTEGER DEFAULT 45,
            is_published INTEGER DEFAULT 1,
            FOREIGN KEY(subject_id) REFERENCES subjects(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS topic_progress (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            topic_id TEXT NOT NULL,
            is_completed INTEGER DEFAULT 0,
            completed_at TIMESTAMP,
            UNIQUE(user_id, topic_id),
            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY(topic_id) REFERENCES topics(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS questions (
            id TEXT PRIMARY KEY,
            topic_id TEXT,
            question_type TEXT NOT NULL, -- NAT, MSQ, MCQ, SUBJECTIVE
            statement TEXT NOT NULL,
            correct_answer TEXT,
            marks_positive REAL DEFAULT 3.0,
            marks_negative REAL DEFAULT 0.0,
            explanation TEXT,
            difficulty TEXT DEFAULT 'Medium',
            is_pyq INTEGER DEFAULT 0,
            pyq_year INTEGER,
            is_verified INTEGER DEFAULT 1,
            FOREIGN KEY(topic_id) REFERENCES topics(id) ON DELETE SET NULL
        );

        CREATE TABLE IF NOT EXISTS question_options (
            id TEXT PRIMARY KEY,
            question_id TEXT NOT NULL,
            option_identifier TEXT NOT NULL, -- A, B, C, D
            option_text TEXT NOT NULL,
            is_correct INTEGER DEFAULT 0,
            order_index INTEGER DEFAULT 0,
            FOREIGN KEY(question_id) REFERENCES questions(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS videos (
            id TEXT PRIMARY KEY,
            topic_id TEXT NOT NULL,
            youtube_video_id TEXT NOT NULL,
            title TEXT NOT NULL,
            channel_name TEXT NOT NULL,
            thumbnail_url TEXT,
            duration_seconds INTEGER NOT NULL,
            description TEXT,
            order_index INTEGER DEFAULT 0,
            FOREIGN KEY(topic_id) REFERENCES topics(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS video_watch_progress (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            video_id TEXT NOT NULL,
            seconds_watched INTEGER DEFAULT 0,
            is_completed INTEGER DEFAULT 0,
            last_watched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(user_id, video_id),
            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY(video_id) REFERENCES videos(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS mock_tests (
            id TEXT PRIMARY KEY,
            exam_id TEXT NOT NULL,
            pattern_id TEXT NOT NULL,
            title TEXT NOT NULL,
            description TEXT,
            instructions TEXT,
            duration_minutes INTEGER NOT NULL,
            total_marks REAL NOT NULL,
            is_published INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(exam_id) REFERENCES examinations(id) ON DELETE CASCADE,
            FOREIGN KEY(pattern_id) REFERENCES examination_patterns(id)
        );

        CREATE TABLE IF NOT EXISTS mock_test_sections (
            id TEXT PRIMARY KEY,
            mock_test_id TEXT NOT NULL,
            name TEXT NOT NULL,
            duration_minutes INTEGER,
            order_index INTEGER DEFAULT 0,
            FOREIGN KEY(mock_test_id) REFERENCES mock_tests(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS mock_test_questions (
            id TEXT PRIMARY KEY,
            mock_test_section_id TEXT NOT NULL,
            question_id TEXT NOT NULL,
            question_order INTEGER NOT NULL,
            custom_marks_positive REAL,
            custom_marks_negative REAL,
            FOREIGN KEY(mock_test_section_id) REFERENCES mock_test_sections(id) ON DELETE CASCADE,
            FOREIGN KEY(question_id) REFERENCES questions(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS test_attempts (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            mock_test_id TEXT NOT NULL,
            started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            submitted_at TIMESTAMP,
            time_spent_seconds INTEGER DEFAULT 0,
            total_score REAL DEFAULT 0.0,
            status TEXT DEFAULT 'IN_PROGRESS', -- IN_PROGRESS, COMPLETED, ABANDONED
            section_scores TEXT, -- JSON
            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY(mock_test_id) REFERENCES mock_tests(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS student_answers (
            id TEXT PRIMARY KEY,
            attempt_id TEXT NOT NULL,
            question_id TEXT NOT NULL,
            status TEXT DEFAULT 'NOT_VISITED', -- NOT_VISITED, NOT_ANSWERED, ANSWERED, MARKED_FOR_REVIEW, ANSWERED_AND_MARKED
            selected_options TEXT, -- JSON array of option IDs
            numerical_value TEXT,
            subjective_text TEXT,
            subjective_image_url TEXT,
            time_spent_seconds INTEGER DEFAULT 0,
            marks_obtained REAL DEFAULT 0.0,
            is_evaluated INTEGER DEFAULT 0,
            UNIQUE(attempt_id, question_id),
            FOREIGN KEY(attempt_id) REFERENCES test_attempts(id) ON DELETE CASCADE,
            FOREIGN KEY(question_id) REFERENCES questions(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS bookmarks (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            item_type TEXT NOT NULL, -- QUESTION, TOPIC, VIDEO, NOTE
            item_id TEXT NOT NULL,
            title TEXT,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(user_id, item_type, item_id),
            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS study_plans (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            exam_id TEXT NOT NULL,
            target_date TEXT NOT NULL,
            daily_study_hours REAL DEFAULT 3.0,
            plan_json TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY(exam_id) REFERENCES examinations(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS daily_goals (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            title TEXT NOT NULL,
            category TEXT NOT NULL, -- REVISION, PRACTICE, MOCK, VIDEO
            target_date TEXT NOT NULL,
            is_completed INTEGER DEFAULT 0,
            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS documents (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            document_type TEXT NOT NULL,
            exam_code TEXT,
            source_filename TEXT,
            total_chunks INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS document_chunks (
            id TEXT PRIMARY KEY,
            document_id TEXT NOT NULL,
            chunk_index INTEGER NOT NULL,
            content TEXT NOT NULL,
            embedding_json TEXT NOT NULL,
            metadata_json TEXT,
            FOREIGN KEY(document_id) REFERENCES documents(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS chat_conversations (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            title TEXT DEFAULT 'Design Mentoring Session',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS chat_messages (
            id TEXT PRIMARY KEY,
            conversation_id TEXT NOT NULL,
            sender TEXT NOT NULL, -- user, mentor, system
            content TEXT NOT NULL,
            citations_json TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(conversation_id) REFERENCES chat_conversations(id) ON DELETE CASCADE
        );
        """)
        question_columns = {
            row["name"] for row in conn.execute("PRAGMA table_info(questions);").fetchall()
        }
        if "correct_answer" not in question_columns:
            conn.execute("ALTER TABLE questions ADD COLUMN correct_answer TEXT;")
