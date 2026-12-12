import uuid
import json
from datetime import datetime, timedelta, timezone
from typing import Dict, Any, List
from app.database.session import get_db
from app.services.scoring_engine import ScoringEngine

def _parse_timestamp(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return parsed.replace(tzinfo=None)


def _utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _paper_unlock_state(conn, user_id: str, tests):
    history = conn.execute(
        """
        SELECT COUNT(*) AS completed_count, MAX(ta.submitted_at) AS latest_submission
        FROM test_attempts ta
        JOIN mock_tests mt ON ta.mock_test_id = mt.id
        JOIN examinations e ON mt.exam_id = e.id
        WHERE ta.user_id = ? AND ta.status = 'COMPLETED' AND e.code = 'UCEED';
        """,
        (user_id,),
    ).fetchone()
    next_test = tests[history["completed_count"] % len(tests)]
    next_available = None
    if history["latest_submission"]:
        next_available = _parse_timestamp(history["latest_submission"]) + timedelta(days=3)
    return next_test["id"], next_available


def list_mock_tests(user_id: str = "") -> List[Dict[str, Any]]:
    with get_db() as conn:
        tests = conn.execute("""
            SELECT mt.*, e.code as exam_code, e.title as exam_title,
                   (SELECT COUNT(*) FROM mock_test_questions mtq 
                    JOIN mock_test_sections mts ON mtq.mock_test_section_id = mts.id 
                    WHERE mts.mock_test_id = mt.id) as question_count
            FROM mock_tests mt
            JOIN examinations e ON mt.exam_id = e.id
            WHERE mt.is_published = 1 AND e.code = 'UCEED'
            ORDER BY mt.id ASC;
        """).fetchall()
        if not tests:
            return []
        next_test_id = None
        next_available = None
        if user_id:
            next_test_id, next_available = _paper_unlock_state(conn, user_id, tests)
        result = []
        for test in tests:
            test_data = dict(test)
            is_next_paper = test["id"] == next_test_id
            test_data["is_next_paper"] = is_next_paper
            test_data["available"] = is_next_paper and (
                next_available is None or _utcnow() >= next_available
            )
            test_data["next_available_at"] = (
                next_available.isoformat() + "Z"
                if is_next_paper and next_available and _utcnow() < next_available
                else None
            )
            result.append(test_data)
        return result

def start_mock_test(mock_test_id: str, user_id: str) -> Dict[str, Any]:
    with get_db() as conn:
        test = conn.execute(
            """
            SELECT mt.* FROM mock_tests mt
            JOIN examinations e ON mt.exam_id = e.id
            WHERE mt.id = ? AND mt.is_published = 1 AND e.code = 'UCEED';
            """,
            (mock_test_id,),
        ).fetchone()
        if not test:
            return {"error": "Mock test not found"}

        tests = conn.execute(
            """
            SELECT mt.id FROM mock_tests mt
            JOIN examinations e ON mt.exam_id = e.id
            WHERE mt.is_published = 1 AND e.code = 'UCEED'
            ORDER BY mt.id ASC;
            """
        ).fetchall()
        next_test_id, next_available = _paper_unlock_state(conn, user_id, tests)
        if next_available and _utcnow() < next_available:
            return {
                "error": "Your next UCEED practice paper unlocks 3 days after your last completed test.",
                "next_available_at": next_available.isoformat() + "Z",
            }
        if mock_test_id != next_test_id:
            return {"error": "Complete the current paper and wait for the next paper to unlock."}

        # Create new attempt
        attempt_id = str(uuid.uuid4())
        conn.execute("""
            INSERT INTO test_attempts (id, user_id, mock_test_id, status, started_at)
            VALUES (?, ?, ?, 'IN_PROGRESS', CURRENT_TIMESTAMP);
        """, (attempt_id, user_id, mock_test_id))

        # Fetch sections and questions
        sections = conn.execute("SELECT * FROM mock_test_sections WHERE mock_test_id = ? ORDER BY order_index ASC;", (mock_test_id,)).fetchall()
        
        full_sections = []
        for s in sections:
            questions = conn.execute("""
                SELECT q.id, q.statement, q.question_type, q.marks_positive, q.marks_negative, mtq.question_order
                FROM mock_test_questions mtq
                JOIN questions q ON mtq.question_id = q.id
                WHERE mtq.mock_test_section_id = ?
                ORDER BY mtq.question_order ASC;
            """, (s["id"],)).fetchall()

            section_questions = []
            for q in questions:
                options = conn.execute("SELECT id, option_identifier, option_text FROM question_options WHERE question_id = ? ORDER BY order_index ASC;", (q["id"],)).fetchall()
                q_dict = dict(q)
                q_dict["options"] = options
                section_questions.append(q_dict)

            full_sections.append({
                "section_id": s["id"],
                "section_name": s["name"],
                "duration_minutes": s["duration_minutes"],
                "questions": section_questions
            })

        return {
            "attempt_id": attempt_id,
            "mock_test": test,
            "total_duration_seconds": test["duration_minutes"] * 60,
            "remaining_seconds": test["duration_minutes"] * 60,
            "sections": full_sections
        }

def heartbeat_save(attempt_id: str, user_id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    answers = payload.get("answers", {})
    time_spent_seconds = payload.get("time_spent_seconds", 0)

    with get_db() as conn:
        attempt = conn.execute("SELECT * FROM test_attempts WHERE id = ? AND user_id = ?;", (attempt_id, user_id)).fetchone()
        if not attempt or attempt["status"] != "IN_PROGRESS":
            return {"error": "Invalid or inactive attempt"}

        question_rows = conn.execute(
            """
                SELECT mtq.question_id, q.question_type, qo.id AS option_id
                FROM mock_test_questions mtq
                JOIN mock_test_sections mts ON mtq.mock_test_section_id = mts.id
                JOIN questions q ON mtq.question_id = q.id
                LEFT JOIN question_options qo ON qo.question_id = q.id
                WHERE mts.mock_test_id = ?;
            """,
            (attempt["mock_test_id"],),
        ).fetchall()
        valid_question_ids = set()
        question_types = {}
        option_ids = {}
        for row in question_rows:
            question_id = row["question_id"]
            valid_question_ids.add(question_id)
            question_types[question_id] = row["question_type"]
            option_ids.setdefault(question_id, set())
            if row["option_id"]:
                option_ids[question_id].add(row["option_id"])
        if not isinstance(answers, dict) or any(q_id not in valid_question_ids for q_id in answers):
            return {"error": "Answer payload contains an invalid question"}

        for q_id, ans in answers.items():
            if not isinstance(ans, dict):
                return {"error": "Invalid answer format"}
            status = ans.get("status", "NOT_VISITED")
            if status not in ("NOT_VISITED", "NOT_ANSWERED", "ANSWERED", "MARKED_FOR_REVIEW", "ANSWERED_AND_MARKED"):
                return {"error": "Invalid answer status"}
            selected_options = ans.get("selected_option_ids", [])
            if not isinstance(selected_options, list) or any(
                not isinstance(option_id, str) or option_id not in option_ids[q_id]
                for option_id in selected_options
            ):
                return {"error": "Invalid selected options"}
            if question_types[q_id] == "MCQ" and len(selected_options) > 1:
                return {"error": "MCQ questions accept only one selected option"}
            selected_opts = json.dumps(selected_options)
            num_val = ans.get("numerical_value", "")
            subj_text = ans.get("subjective_text", "")
            if not isinstance(num_val, (str, int, float)) or not isinstance(subj_text, str):
                return {"error": "Invalid answer value"}
            q_time = ans.get("time_spent_seconds", 0)

        conn.execute("UPDATE test_attempts SET time_spent_seconds = ? WHERE id = ?;", (time_spent_seconds, attempt_id))
        for q_id, ans in answers.items():
            status = ans.get("status", "NOT_VISITED")
            selected_opts = json.dumps(ans.get("selected_option_ids", []))
            num_val = str(ans.get("numerical_value", ""))
            subj_text = ans.get("subjective_text", "")
            q_time = ans.get("time_spent_seconds", 0)
            conn.execute("""
                INSERT INTO student_answers (id, attempt_id, question_id, status, selected_options, numerical_value, subjective_text, time_spent_seconds)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(attempt_id, question_id) DO UPDATE SET
                    status=excluded.status,
                    selected_options=excluded.selected_options,
                    numerical_value=excluded.numerical_value,
                    subjective_text=excluded.subjective_text,
                    time_spent_seconds=excluded.time_spent_seconds;
            """, (str(uuid.uuid4()), attempt_id, q_id, status, selected_opts, num_val, subj_text, q_time))

        return {"saved": True, "timestamp": _utcnow().isoformat() + "Z"}

def submit_mock_test(attempt_id: str, user_id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    save_result = heartbeat_save(attempt_id, user_id, payload)
    if "error" in save_result:
        return save_result

    with get_db() as conn:
        attempt = conn.execute("SELECT * FROM test_attempts WHERE id = ? AND user_id = ?;", (attempt_id, user_id)).fetchone()
        if not attempt:
            return {"error": "Attempt not found"}
        if attempt["status"] != "IN_PROGRESS":
            return {"error": "This attempt has already been submitted"}

        answers = conn.execute("""
            SELECT q.id AS question_id, q.question_type, q.correct_answer, q.marks_positive,
                   q.marks_negative, sa.id AS answer_id, sa.status,
                   sa.selected_options, sa.numerical_value, sa.subjective_text
            FROM mock_test_questions mtq
            JOIN mock_test_sections mts ON mtq.mock_test_section_id = mts.id
            JOIN questions q ON mtq.question_id = q.id
            LEFT JOIN student_answers sa ON sa.question_id = q.id AND sa.attempt_id = ?
            WHERE mts.mock_test_id = ?
            ORDER BY mts.order_index, mtq.question_order;
        """, (attempt_id, attempt["mock_test_id"])).fetchall()

        total_score = 0.0
        correct_count = 0
        incorrect_count = 0
        unattempted_count = 0
        subjective_pending_count = 0

        for a in answers:
            q_type = a["question_type"]
            if q_type == "SUBJECTIVE":
                subjective_pending_count += 1
                unattempted_count += not bool(a["subjective_text"] and a["subjective_text"].strip())
                continue

            options = conn.execute(
                "SELECT id, is_correct FROM question_options WHERE question_id = ?;",
                (a["question_id"],),
            ).fetchall()
            all_opts = [opt["id"] for opt in options]
            correct_opts = [opt["id"] for opt in options if opt["is_correct"] == 1]

            score = 0.0
            selected_values = json.loads(a["selected_options"]) if a["selected_options"] else []
            has_response = bool(
                (q_type == "NAT" and a["numerical_value"] is not None and str(a["numerical_value"]).strip())
                or (q_type in ("MSQ", "MCQ") and selected_values)
            )
            if not a["answer_id"] or not has_response:
                unattempted_count += 1
            else:
                if q_type == "NAT":
                    res = ScoringEngine.evaluate_nat(
                        a["numerical_value"] or "", a["correct_answer"] or "",
                        a["marks_positive"], a["marks_negative"],
                    )
                    score = res["marks"]
                    if res["is_correct"]:
                        correct_count += 1
                    else:
                        incorrect_count += 1
                elif q_type == "MSQ":
                    res = ScoringEngine.evaluate_msq(selected_values, correct_opts, all_opts)
                    score = res["marks"]
                    if score > 0:
                        correct_count += 1
                    elif score < 0:
                        incorrect_count += 1
                elif q_type == "MCQ":
                    selected_id = selected_values[0] if len(selected_values) == 1 else None
                    correct_id = correct_opts[0] if correct_opts else ""
                    res = ScoringEngine.evaluate_mcq(selected_id, correct_id, a["marks_positive"], a["marks_negative"])
                    score = res["marks"]
                    if res["is_correct"]:
                        correct_count += 1
                    else:
                        incorrect_count += 1
            total_score += score
            if a["answer_id"]:
                conn.execute(
                    "UPDATE student_answers SET marks_obtained = ?, is_evaluated = 1 WHERE id = ?;",
                    (score, a["answer_id"]),
                )

        # Mark attempt completed
        conn.execute("""
            UPDATE test_attempts 
            SET status = 'COMPLETED', submitted_at = CURRENT_TIMESTAMP, total_score = ?
            WHERE id = ?;
        """, (total_score, attempt_id))

        return {
            "attempt_id": attempt_id,
            "status": "COMPLETED",
            "total_score": round(total_score, 2),
            "correct_answers": correct_count,
            "incorrect_answers": incorrect_count,
            "unattempted_questions": unattempted_count,
            "accuracy_percentage": round((correct_count / max(correct_count + incorrect_count, 1)) * 100, 1),
            "subjective_questions_pending": subjective_pending_count,
            "score_is_provisional": subjective_pending_count > 0,
        }

def get_mock_test_results(attempt_id: str, user_id: str) -> Dict[str, Any]:
    with get_db() as conn:
        attempt = conn.execute("""
            SELECT ta.*, mt.title as test_title, mt.total_marks, mt.duration_minutes, e.code as exam_code
            FROM test_attempts ta
            JOIN mock_tests mt ON ta.mock_test_id = mt.id
            JOIN examinations e ON mt.exam_id = e.id
            WHERE ta.id = ? AND ta.user_id = ?;
        """, (attempt_id, user_id)).fetchone()

        if not attempt:
            return {"error": "Attempt not found"}
        if attempt["status"] != "COMPLETED":
            return {"error": "This test has not been submitted"}

        answers = conn.execute("""
            SELECT q.id AS question_id, q.statement, q.question_type, q.marks_positive,
                   q.marks_negative, q.explanation, sa.status, sa.selected_options,
                   sa.numerical_value, sa.subjective_text, sa.marks_obtained, sa.is_evaluated
            FROM mock_test_questions mtq
            JOIN mock_test_sections mts ON mtq.mock_test_section_id = mts.id
            JOIN questions q ON mtq.question_id = q.id
            LEFT JOIN student_answers sa ON sa.question_id = q.id AND sa.attempt_id = ?
            WHERE mts.mock_test_id = ?
            ORDER BY mts.order_index, mtq.question_order;
        """, (attempt_id, attempt["mock_test_id"])).fetchall()

        detailed_breakdown = []
        for a in answers:
            opts = conn.execute(
                """
                SELECT id, option_identifier, option_text, is_correct
                FROM question_options WHERE question_id = ? ORDER BY order_index ASC;
                """,
                (a["question_id"],),
            ).fetchall()
            a_dict = dict(a)
            a_dict["options"] = opts
            a_dict["selected_options"] = json.loads(a["selected_options"]) if a["selected_options"] else []
            detailed_breakdown.append(a_dict)

        subjective_pending = sum(
            answer["question_type"] == "SUBJECTIVE" for answer in detailed_breakdown
        )
        return {
            "attempt": attempt,
            "question_solutions": detailed_breakdown,
            "subjective_questions_pending": subjective_pending,
            "score_is_provisional": subjective_pending > 0,
        }
