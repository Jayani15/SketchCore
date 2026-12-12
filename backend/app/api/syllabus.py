import uuid
from typing import Dict, Any, List
from app.database.session import get_db

def get_examinations() -> List[Dict[str, Any]]:
    with get_db() as conn:
        return conn.execute(
            "SELECT * FROM examinations WHERE code = 'UCEED' AND is_active = 1;"
        ).fetchall()

def get_examination_syllabus(exam_code: str, user_id: str) -> Dict[str, Any]:
    if exam_code.upper() != "UCEED":
        return {"error": "Only UCEED preparation is available"}

    with get_db() as conn:
        exam = conn.execute(
            "SELECT * FROM examinations WHERE code = 'UCEED' AND is_active = 1;"
        ).fetchone()
        if not exam:
            return {"error": "Examination not found"}
        
        subjects = conn.execute("SELECT * FROM subjects WHERE exam_id = ? ORDER BY order_index ASC;", (exam["id"],)).fetchall()
        
        tree = []
        for sub in subjects:
            topics = conn.execute("""
                SELECT t.*, 
                       COALESCE(tp.is_completed, 0) as is_completed,
                       (SELECT COUNT(*) FROM questions q WHERE q.topic_id = t.id) as question_count,
                       (SELECT COUNT(*) FROM videos v WHERE v.topic_id = t.id) as video_count
                FROM topics t
                LEFT JOIN topic_progress tp ON t.id = tp.topic_id AND tp.user_id = ?
                WHERE t.subject_id = ?
                ORDER BY t.order_index ASC;
            """, (user_id, sub["id"])).fetchall()

            tree.append({
                "subject_id": sub["id"],
                "subject_name": sub["name"],
                "slug": sub["slug"],
                "topics": topics
            })

        return {
            "examination": exam,
            "subjects": tree
        }

def get_topic_detail(topic_id: str, user_id: str) -> Dict[str, Any]:
    with get_db() as conn:
        topic = conn.execute("""
            SELECT t.*, s.name as subject_name, e.code as exam_code, e.title as exam_title,
                   COALESCE(tp.is_completed, 0) as is_completed
            FROM topics t
            JOIN subjects s ON t.subject_id = s.id
            JOIN examinations e ON s.exam_id = e.id
            LEFT JOIN topic_progress tp ON t.id = tp.topic_id AND tp.user_id = ?
            WHERE t.id = ? AND e.code = 'UCEED';
        """, (user_id, topic_id)).fetchone()
        
        if not topic:
            return {"error": "Topic not found"}

        videos = conn.execute("SELECT * FROM videos WHERE topic_id = ? ORDER BY order_index ASC;", (topic_id,)).fetchall()
        questions = conn.execute(
            """
            SELECT id, statement, question_type, difficulty, marks_positive, marks_negative, explanation
            FROM questions WHERE topic_id = ?;
            """,
            (topic_id,),
        ).fetchall()

        # Fetch options for each question
        formatted_questions = []
        for q in questions:
            options = conn.execute(
                """
                SELECT id, option_identifier, option_text
                FROM question_options WHERE question_id = ? ORDER BY order_index ASC;
                """,
                (q["id"],),
            ).fetchall()
            q_dict = dict(q)
            q_dict["options"] = options
            formatted_questions.append(q_dict)

        return {
            "topic": topic,
            "videos": videos,
            "questions": formatted_questions
        }

def toggle_topic_progress(topic_id: str, user_id: str) -> Dict[str, Any]:
    with get_db() as conn:
        existing = conn.execute("SELECT * FROM topic_progress WHERE user_id = ? AND topic_id = ?;", (user_id, topic_id)).fetchone()
        if existing:
            new_status = 0 if existing["is_completed"] == 1 else 1
            conn.execute("UPDATE topic_progress SET is_completed = ?, completed_at = CURRENT_TIMESTAMP WHERE id = ?;", (new_status, existing["id"]))
            return {"is_completed": bool(new_status)}
        else:
            conn.execute("INSERT INTO topic_progress (id, user_id, topic_id, is_completed, completed_at) VALUES (?, ?, ?, 1, CURRENT_TIMESTAMP);", (str(uuid.uuid4()), user_id, topic_id))
            return {"is_completed": True}
