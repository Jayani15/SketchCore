import json
from typing import Dict, Any, List, Optional
from app.database.session import get_db
from app.services.scoring_engine import ScoringEngine

def get_practice_questions(
    exam_code: Optional[str] = None,
    topic_id: Optional[str] = None,
    difficulty: Optional[str] = None,
    question_type: Optional[str] = None,
    limit: int = 20
) -> List[Dict[str, Any]]:
    if exam_code and exam_code.upper() != "UCEED":
        return []

    limit = min(max(limit, 1), 200)
    with get_db() as conn:
        query = """
            SELECT q.id, q.topic_id, q.question_type, q.statement, q.marks_positive,
                   q.marks_negative, q.explanation, q.difficulty, q.is_pyq, q.pyq_year,
                   t.title as topic_title, s.name as subject_name, e.code as exam_code
            FROM questions q
            LEFT JOIN topics t ON q.topic_id = t.id
            LEFT JOIN subjects s ON t.subject_id = s.id
            LEFT JOIN examinations e ON s.exam_id = e.id
            WHERE e.code = 'UCEED' AND q.is_verified = 1
        """
        params = []
        if topic_id:
            query += " AND q.topic_id = ?"
            params.append(topic_id)
        if difficulty:
            query += " AND q.difficulty = ?"
            params.append(difficulty)
        if question_type:
            query += " AND q.question_type = ?"
            params.append(question_type)
            
        query += " ORDER BY RANDOM() LIMIT ?;"
        params.append(limit)

        questions = conn.execute(query, tuple(params)).fetchall()

        result = []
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
            result.append(q_dict)

        return result

def verify_practice_answer(question_id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    with get_db() as conn:
        q = conn.execute("SELECT * FROM questions WHERE id = ?;", (question_id,)).fetchone()
        if not q:
            return {"error": "Question not found"}

        q_type = q["question_type"]
        options = conn.execute("SELECT id, option_identifier, is_correct FROM question_options WHERE question_id = ?;", (question_id,)).fetchall()
        all_option_ids = [opt["id"] for opt in options]
        correct_option_ids = [opt["id"] for opt in options if opt["is_correct"] == 1]

        if q_type == "NAT":
            user_val = payload.get("numerical_value", "")
            correct_val = q["correct_answer"]
            if correct_val is None:
                return {"error": "This numerical question has no verified answer yet"}
            eval_res = ScoringEngine.evaluate_nat(user_val, correct_val, q["marks_positive"], q["marks_negative"])
            return {
                "question_id": question_id,
                "question_type": q_type,
                "is_correct": eval_res["is_correct"],
                "marks_obtained": eval_res["marks"],
                "correct_answer": correct_val,
                "explanation": q["explanation"]
            }

        elif q_type == "MSQ":
            selected_ids = payload.get("selected_option_ids", [])
            eval_res = ScoringEngine.evaluate_msq(selected_ids, correct_option_ids, all_option_ids)
            return {
                "question_id": question_id,
                "question_type": q_type,
                "is_correct": eval_res["is_correct"],
                "marks_obtained": eval_res["marks"],
                "correct_option_ids": correct_option_ids,
                "explanation": q["explanation"]
            }

        elif q_type == "MCQ":
            selected_id = payload.get("selected_option_id")
            correct_id = correct_option_ids[0] if correct_option_ids else ""
            eval_res = ScoringEngine.evaluate_mcq(selected_id, correct_id, q["marks_positive"], q["marks_negative"])
            return {
                "question_id": question_id,
                "question_type": q_type,
                "is_correct": eval_res["is_correct"],
                "marks_obtained": eval_res["marks"],
                "correct_option_id": correct_id,
                "explanation": q["explanation"]
            }

        elif q_type == "SUBJECTIVE":
            return {
                "question_id": question_id,
                "question_type": q_type,
                "is_correct": False,
                "score_is_provisional": True,
                "marks_obtained": None,
                "rubric_breakdown": {
                    "Perspective and viewpoint": "Check that the eye level and receding lines are consistent.",
                    "Composition and depth": "Check the placement of foreground, middle ground and background.",
                    "Proportion and gesture": "Check that figures and objects feel believable in relation to one another.",
                    "Light and communication": "Check that tone and line work make the scene easy to read."
                },
                "explanation": q["explanation"]
            }
        
        return {"error": "Unsupported question type"}
