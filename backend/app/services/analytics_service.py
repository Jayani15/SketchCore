from datetime import datetime, timedelta
from typing import Dict, Any

from app.database.session import get_db


class AnalyticsService:
    @staticmethod
    def get_student_dashboard_metrics(user_id: str) -> Dict[str, Any]:
        with get_db() as conn:
            solved_row = conn.execute(
                """
                SELECT COUNT(*) AS total_solved,
                       SUM(CASE WHEN sa.marks_obtained > 0 THEN 1 ELSE 0 END) AS correct_count
                FROM student_answers sa
                JOIN test_attempts ta ON sa.attempt_id = ta.id
                JOIN questions q ON sa.question_id = q.id
                JOIN mock_tests mt ON ta.mock_test_id = mt.id
                JOIN examinations e ON mt.exam_id = e.id
                WHERE ta.user_id = ? AND e.code = 'UCEED' AND ta.status = 'COMPLETED'
                  AND sa.status IN ('ANSWERED', 'ANSWERED_AND_MARKED')
                  AND q.question_type != 'SUBJECTIVE';
                """,
                (user_id,),
            ).fetchone()
            total_solved = solved_row["total_solved"] or 0
            correct_count = solved_row["correct_count"] or 0
            accuracy = round(correct_count / total_solved * 100, 1) if total_solved else 0

            tests_row = conn.execute(
                """
                SELECT COUNT(*) AS test_count, AVG(ta.total_score) AS avg_score
                FROM test_attempts ta
                JOIN mock_tests mt ON ta.mock_test_id = mt.id
                JOIN examinations e ON mt.exam_id = e.id
                WHERE ta.user_id = ? AND ta.status = 'COMPLETED' AND e.code = 'UCEED';
                """,
                (user_id,),
            ).fetchone()

            topic_row = conn.execute(
                """
                SELECT COUNT(t.id) AS total_topics,
                       SUM(CASE WHEN tp.is_completed = 1 THEN 1 ELSE 0 END) AS completed_topics
                FROM topics t
                JOIN subjects s ON t.subject_id = s.id
                JOIN examinations e ON s.exam_id = e.id
                LEFT JOIN topic_progress tp ON t.id = tp.topic_id AND tp.user_id = ?
                WHERE e.code = 'UCEED' AND t.is_published = 1;
                """,
                (user_id,),
            ).fetchone()
            total_topics = topic_row["total_topics"] or 0
            completed_topics = topic_row["completed_topics"] or 0
            progress = round(completed_topics / total_topics * 100) if total_topics else 0

            goals = conn.execute(
                """
                SELECT id, title, category, is_completed
                FROM daily_goals WHERE user_id = ? ORDER BY rowid;
                """,
                (user_id,),
            ).fetchall()

            activity_rows = conn.execute(
                """
                SELECT completed_at AS activity_at FROM topic_progress
                WHERE user_id = ? AND is_completed = 1 AND completed_at IS NOT NULL
                UNION ALL
                SELECT ta.submitted_at AS activity_at
                FROM test_attempts ta
                JOIN mock_tests mt ON ta.mock_test_id = mt.id
                JOIN examinations e ON mt.exam_id = e.id
                WHERE ta.user_id = ? AND ta.status = 'COMPLETED' AND e.code = 'UCEED'
                UNION ALL
                SELECT cm.created_at AS activity_at
                FROM chat_messages cm
                JOIN chat_conversations cc ON cm.conversation_id = cc.id
                WHERE cc.user_id = ? AND cm.sender = 'user';
                """,
                (user_id, user_id, user_id),
            ).fetchall()
            activity_dates = {
                str(row["activity_at"])[:10]
                for row in activity_rows
                if row["activity_at"]
            }
            today = datetime.utcnow().date()
            streak_anchor = today if today.isoformat() in activity_dates else today - timedelta(days=1)
            streak = 0
            while streak_anchor.isoformat() in activity_dates:
                streak += 1
                streak_anchor -= timedelta(days=1)

            return {
                "study_streak_days": streak,
                "total_questions_solved": total_solved,
                "total_mock_tests_completed": tests_row["test_count"] or 0,
                "average_test_score": round(tests_row["avg_score"], 1) if tests_row["avg_score"] is not None else 0,
                "overall_accuracy_percentage": accuracy,
                "uceed_progress_percentage": progress,
                "daily_goals": goals,
                "strongest_topics": [],
                "weakest_topics": [],
                "recommendations": [
                    "Work through every syllabus topic, then revisit the areas where practice feels least certain.",
                    "Use timed NAT, MSQ and MCQ sets to practise accuracy and pacing.",
                    "Draw and self-review a Part B response regularly using the lesson rubrics.",
                ],
            }
