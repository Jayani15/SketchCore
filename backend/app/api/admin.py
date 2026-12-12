import uuid
import json
from typing import Dict, Any, List
from app.database.session import get_db
from app.api.auth import create_student_account
from app.services.rag_engine import text_to_embedding

def admin_list_users() -> List[Dict[str, Any]]:
    with get_db() as conn:
        return conn.execute("SELECT id, email, full_name, role, is_active, created_at, last_login_at FROM users ORDER BY created_at DESC;").fetchall()

def admin_create_user(payload: Dict[str, Any]) -> Dict[str, Any]:
    role = payload.get("role", "student")
    if role != "student":
        return {"error": "Only student accounts can be created through this form.", "status_code": 400}
    result = create_student_account(
        payload.get("email"),
        payload.get("password"),
        payload.get("full_name"),
    )
    if not result.get("success"):
        return {"error": result["error"], "status_code": result.get("status_code", 400)}
    return {
        **result["data"],
        "full_name": result["data"]["name"],
    }

def admin_add_question(payload: Dict[str, Any]) -> Dict[str, Any]:
    q_id = str(uuid.uuid4())
    topic_id = payload.get("topic_id")
    q_type = payload.get("question_type", "MCQ")
    statement = payload.get("statement")
    pos_marks = float(payload.get("marks_positive", 3.0))
    neg_marks = float(payload.get("marks_negative", 0.0))
    explanation = payload.get("explanation", "")
    difficulty = payload.get("difficulty", "Medium")
    options = payload.get("options", []) # [{"identifier": "A", "text": "...", "is_correct": True}]

    with get_db() as conn:
        conn.execute("""
            INSERT INTO questions (id, topic_id, question_type, statement, marks_positive, marks_negative, explanation, difficulty)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?);
        """, (q_id, topic_id, q_type, statement, pos_marks, neg_marks, explanation, difficulty))

        for opt in options:
            conn.execute("""
                INSERT INTO question_options (id, question_id, option_identifier, option_text, is_correct)
                VALUES (?, ?, ?, ?, ?);
            """, (str(uuid.uuid4()), q_id, opt.get("identifier"), opt.get("text"), 1 if opt.get("is_correct") else 0))

        return {"id": q_id, "statement": statement, "question_type": q_type}

def admin_ingest_knowledge_document(payload: Dict[str, Any]) -> Dict[str, Any]:
    doc_id = str(uuid.uuid4())
    title = payload.get("title")
    doc_type = payload.get("document_type", "THEORY_NOTE")
    exam_code = payload.get("exam_code", "UCEED")
    content = payload.get("content", "")

    # Split into chunks of ~300 chars
    paragraphs = [p.strip() for p in content.split("\n\n") if p.strip()]
    if not paragraphs:
        paragraphs = [content]

    with get_db() as conn:
        conn.execute("""
            INSERT INTO documents (id, title, document_type, exam_code, total_chunks)
            VALUES (?, ?, ?, ?, ?);
        """, (doc_id, title, doc_type, exam_code, len(paragraphs)))

        for idx, chunk_text in enumerate(paragraphs):
            c_id = str(uuid.uuid4())
            emb = text_to_embedding(chunk_text)
            meta = json.dumps({"page": idx + 1, "section": title, "exam": exam_code})
            conn.execute("""
                INSERT INTO document_chunks (id, document_id, chunk_index, content, embedding_json, metadata_json)
                VALUES (?, ?, ?, ?, ?, ?);
            """, (c_id, doc_id, idx + 1, chunk_text, json.dumps(emb), meta))

        return {"document_id": doc_id, "title": title, "chunks_created": len(paragraphs)}
