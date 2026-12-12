import hashlib
import json
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from http.server import ThreadingHTTPServer
from urllib.request import Request, urlopen
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from run_server import PrepFasterHTTPHandler
from app.api.admin import admin_create_user
from app.api.auth import login_user, register_student
from app.api.mock_tests import (
    get_mock_test_results,
    list_mock_tests,
    start_mock_test,
    submit_mock_test,
)
from app.api.practice import get_practice_questions, verify_practice_answer
from app.api.syllabus import get_examination_syllabus, get_examinations
from app.core.config import settings
from app.database import session
from app.database.seed_data import seed_all
from app.core.security import verify_password
from app.services.scoring_engine import ScoringEngine


class UceedPreparationTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = str(Path(self.temp_dir.name) / "prepfaster-test.db")
        self.db_patcher = patch.object(session, "DB_FILE", self.db_path)
        self.db_patcher.start()
        self.demo_patcher = patch.object(settings, "SEED_DEMO_USERS", True)
        self.demo_patcher.start()
        seed_all()
        self.user = login_user("student@prepfaster.com", "student123")["data"]["user"]

    def tearDown(self):
        self.demo_patcher.stop()
        self.db_patcher.stop()
        self.temp_dir.cleanup()

    def test_seed_contains_only_uceed_and_full_2027_question_pattern(self):
        self.assertEqual([exam["code"] for exam in get_examinations()], ["UCEED"])
        self.assertIn("error", get_examination_syllabus("NIFT_BDES", self.user["id"]))

        conn = session.get_db_connection()
        try:
            pattern = conn.execute(
                """
                SELECT ep.* FROM examination_patterns ep
                JOIN examinations e ON ep.exam_id = e.id WHERE e.code = 'UCEED';
                """
            ).fetchone()
            rules = json.loads(pattern["section_rules"])
            self.assertEqual(pattern["total_duration_minutes"], 180)
            self.assertEqual(pattern["total_marks"], 300)
            self.assertEqual(rules["part_a"]["total_marks"], 200)
            self.assertEqual(
                [(section["type"], section["count"]) for section in rules["part_a"]["sections"]],
                [("NAT", 14), ("MSQ", 15), ("MCQ", 28)],
            )
            self.assertEqual(rules["part_b"]["total_marks"], 100)
            paper_counts = conn.execute(
                """
                SELECT mt.id, COUNT(mtq.id) AS count FROM mock_tests mt
                JOIN mock_test_questions mtq ON mtq.mock_test_section_id IN (
                    SELECT id FROM mock_test_sections WHERE mock_test_id = mt.id
                )
                JOIN examinations e ON mt.exam_id = e.id
                WHERE e.code = 'UCEED' GROUP BY mt.id;
                """
            ).fetchall()
            self.assertEqual(len(paper_counts), 2)
            self.assertTrue(all(paper["count"] == 59 for paper in paper_counts))
            type_counts = conn.execute(
                """
                SELECT mt.id, q.question_type, COUNT(*) AS count
                FROM mock_tests mt
                JOIN mock_test_sections mts ON mts.mock_test_id = mt.id
                JOIN mock_test_questions mtq ON mtq.mock_test_section_id = mts.id
                JOIN questions q ON q.id = mtq.question_id
                JOIN examinations e ON mt.exam_id = e.id
                WHERE e.code = 'UCEED' GROUP BY mt.id, q.question_type;
                """
            ).fetchall()
            expected_type_counts = {"NAT": 14, "MSQ": 15, "MCQ": 28, "SUBJECTIVE": 2}
            for paper in paper_counts:
                self.assertEqual(
                    {
                        row["question_type"]: row["count"]
                        for row in type_counts
                        if row["id"] == paper["id"]
                    },
                    expected_type_counts,
                )
            unique_question_count = conn.execute(
                """
                SELECT COUNT(DISTINCT mtq.question_id) AS count
                FROM mock_test_questions mtq
                JOIN mock_test_sections mts ON mtq.mock_test_section_id = mts.id
                JOIN mock_tests mt ON mts.mock_test_id = mt.id
                JOIN examinations e ON mt.exam_id = e.id
                WHERE e.code = 'UCEED';
                """
            ).fetchone()["count"]
            self.assertEqual(unique_question_count, 118)
            paper_two_answer_positions = conn.execute(
                """
                SELECT COUNT(DISTINCT qo.option_identifier) AS count
                FROM question_options qo
                JOIN mock_test_questions mtq ON mtq.question_id = qo.question_id
                JOIN mock_test_sections mts ON mtq.mock_test_section_id = mts.id
                WHERE mts.mock_test_id = 'mock_uceed_full_length_2027_02'
                  AND qo.is_correct = 1;
                """
            ).fetchone()["count"]
            self.assertEqual(paper_two_answer_positions, 4)
            topic_count = conn.execute(
                """
                SELECT COUNT(*) AS count FROM topics t
                JOIN subjects s ON t.subject_id = s.id
                JOIN examinations e ON s.exam_id = e.id
                WHERE e.code = 'UCEED' AND t.is_published = 1;
                """
            ).fetchone()["count"]
            self.assertEqual(topic_count, 30)
        finally:
            conn.close()

    def test_msq_scoring_matches_official_partial_and_penalty_rules(self):
        all_ids = ["A", "B", "C", "D"]
        self.assertEqual(ScoringEngine.evaluate_msq(["A", "B", "C", "D"], all_ids, all_ids)["marks"], 4)
        self.assertEqual(ScoringEngine.evaluate_msq(["A", "B", "C"], all_ids, all_ids)["marks"], 3)
        self.assertEqual(ScoringEngine.evaluate_msq(["A", "B"], ["A", "B", "C"], all_ids)["marks"], 2)
        self.assertEqual(ScoringEngine.evaluate_msq(["A"], ["A", "B"], all_ids)["marks"], 1)
        self.assertEqual(ScoringEngine.evaluate_msq(["A"], [], all_ids)["marks"], -1)
        self.assertEqual(ScoringEngine.evaluate_msq(["unknown"], ["A", "B"], all_ids)["marks"], -1)
        self.assertEqual(ScoringEngine.evaluate_msq([], ["A", "B"], all_ids)["marks"], 0)

    def test_student_registration_creates_a_loginable_student_and_rejects_duplicates(self):
        created = register_student("  New.Student@Example.com ", "SecurePass123", "New Student")
        self.assertTrue(created["success"])
        self.assertEqual(created["data"]["user"]["email"], "new.student@example.com")
        self.assertEqual(created["data"]["user"]["role"], "student")
        self.assertTrue(created["data"]["access_token"])

        logged_in = login_user("NEW.STUDENT@example.com", "SecurePass123")
        self.assertTrue(logged_in["success"])
        self.assertEqual(logged_in["data"]["user"]["id"], created["data"]["user"]["id"])

        conn = session.get_db_connection()
        try:
            stored = conn.execute(
                "SELECT hashed_password FROM users WHERE id = ?;",
                (created["data"]["user"]["id"],),
            ).fetchone()["hashed_password"]
        finally:
            conn.close()
        self.assertNotEqual(stored, "SecurePass123")
        self.assertTrue(verify_password("SecurePass123", stored))

        duplicate = register_student("NEW.STUDENT@example.com", "SecurePass123", "Another Student")
        self.assertFalse(duplicate["success"])
        self.assertEqual(duplicate["status_code"], 409)
        invalid = register_student("not-an-email", "short", "")
        self.assertFalse(invalid["success"])
        self.assertEqual(invalid["status_code"], 422)

    def test_registration_toggle_and_admin_user_creation_are_student_only(self):
        with patch("app.api.auth.settings.ALLOW_PUBLIC_REGISTRATION", False):
            disabled = register_student("blocked@example.com", "SecurePass123", "Blocked Student")
        self.assertFalse(disabled["success"])
        self.assertEqual(disabled["status_code"], 403)

        rejected_admin = admin_create_user({
            "email": "new-admin@example.com",
            "password": "SecurePass123",
            "full_name": "Unexpected Admin",
            "role": "admin",
        })
        self.assertIn("error", rejected_admin)

        created_student = admin_create_user({
            "email": "admin-created@example.com",
            "password": "SecurePass123",
            "full_name": "Provisioned Student",
            "role": "student",
        })
        self.assertEqual(created_student["role"], "student")
        self.assertTrue(login_user("admin-created@example.com", "SecurePass123")["success"])

    def test_registration_rate_limit_is_per_client_and_configurable(self):
        with patch.object(settings, "REGISTRATION_LIMIT_PER_HOUR", 2):
            first = register_student(
                "first.signup@example.com", "SecurePass123", "First Student", "192.0.2.10"
            )
            second = register_student(
                "second.signup@example.com", "SecurePass123", "Second Student", "192.0.2.10"
            )
            blocked = register_student(
                "third.signup@example.com", "SecurePass123", "Third Student", "192.0.2.10"
            )
            other_client = register_student(
                "fourth.signup@example.com", "SecurePass123", "Fourth Student", "192.0.2.11"
            )

        self.assertTrue(first["success"])
        self.assertTrue(second["success"])
        self.assertFalse(blocked["success"])
        self.assertEqual(blocked["status_code"], 429)
        self.assertTrue(other_client["success"])

    def test_unified_server_cors_allows_only_configured_origins(self):
        with patch.object(settings, "CORS_ORIGINS", ["https://students.example"]):
            server = ThreadingHTTPServer(("127.0.0.1", 0), PrepFasterHTTPHandler)
            thread = threading.Thread(target=server.serve_forever)
            thread.start()
            try:
                address = "http://127.0.0.1:{}/api/health".format(server.server_port)
                allowed_request = Request(address, headers={"Origin": "https://students.example"})
                with urlopen(allowed_request) as response:
                    self.assertEqual(
                        response.headers.get("Access-Control-Allow-Origin"),
                        "https://students.example",
                    )

                blocked_request = Request(address, headers={"Origin": "https://untrusted.example"})
                with urlopen(blocked_request) as response:
                    self.assertIsNone(response.headers.get("Access-Control-Allow-Origin"))
                    self.assertEqual(response.headers.get("Vary"), "Origin")
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=2)

    def test_fresh_database_does_not_seed_demo_accounts_and_is_restart_safe(self):
        isolated_dir = tempfile.TemporaryDirectory()
        isolated_path = str(Path(isolated_dir.name) / "production.db")
        try:
            with patch.object(session, "DB_FILE", isolated_path), \
                    patch.object(settings, "APP_ENV", "production"), \
                    patch.object(settings, "SECRET_KEY", "test-production-secret-" + "x" * 40), \
                    patch.object(settings, "SEED_DEMO_USERS", False), \
                    patch.object(settings, "BOOTSTRAP_ADMIN_EMAIL", "owner@example.com"), \
                    patch.object(settings, "BOOTSTRAP_ADMIN_PASSWORD", "StrongOwnerPass123"), \
                    patch.object(settings, "BOOTSTRAP_ADMIN_NAME", "Site Owner"):
                seed_all()
                seed_all()
                conn = session.get_db_connection()
                try:
                    users = conn.execute(
                        "SELECT email, role FROM users ORDER BY email;"
                    ).fetchall()
                    self.assertEqual(users, [{"email": "owner@example.com", "role": "admin"}])
                    self.assertEqual(
                        conn.execute("SELECT COUNT(*) AS count FROM topics;").fetchone()["count"],
                        30,
                    )
                finally:
                    conn.close()
        finally:
            isolated_dir.cleanup()

    def test_production_disables_unchanged_demo_accounts_and_requires_admin_setup(self):
        with patch.object(settings, "APP_ENV", "production"), \
                patch.object(settings, "SECRET_KEY", "test-production-secret-" + "x" * 40), \
                patch.object(settings, "BOOTSTRAP_ADMIN_EMAIL", ""), \
                patch.object(settings, "BOOTSTRAP_ADMIN_PASSWORD", ""):
            with self.assertRaisesRegex(RuntimeError, "BOOTSTRAP_ADMIN_EMAIL"):
                seed_all()

        conn = session.get_db_connection()
        try:
            demo_users = conn.execute(
                """
                SELECT email, is_active FROM users
                WHERE email IN ('admin@prepfaster.com', 'student@prepfaster.com');
                """
            ).fetchall()
        finally:
            conn.close()
        self.assertEqual(len(demo_users), 2)
        self.assertTrue(all(user["is_active"] == 0 for user in demo_users))

    def test_legacy_passwords_can_log_in_and_are_rehashed(self):
        legacy_hash = hashlib.sha256(
            ("prepfaster_salt_2026" + "student123").encode("utf-8")
        ).hexdigest()
        conn = session.get_db_connection()
        try:
            conn.execute(
                "UPDATE users SET hashed_password = ? WHERE email = ?;",
                (legacy_hash, "student@prepfaster.com"),
            )
            conn.commit()
        finally:
            conn.close()

        self.assertTrue(login_user("student@prepfaster.com", "student123")["success"])
        conn = session.get_db_connection()
        try:
            upgraded_hash = conn.execute(
                "SELECT hashed_password FROM users WHERE email = ?;",
                ("student@prepfaster.com",),
            ).fetchone()["hashed_password"]
        finally:
            conn.close()
        self.assertTrue(upgraded_hash.startswith("pbkdf2_sha256$"))

    def test_practice_hides_answers_and_uses_saved_nat_answer(self):
        questions = get_practice_questions(exam_code="UCEED", limit=200)
        self.assertEqual(len(questions), 118)
        self.assertTrue(all("correct_answer" not in question for question in questions))
        self.assertEqual(get_practice_questions(exam_code="NIFT_BDES"), [])

        result = verify_practice_answer("q_nat_cube", {"numerical_value": "48"})
        self.assertTrue(result["is_correct"])
        self.assertEqual(result["marks_obtained"], 4)
        wrong_result = verify_practice_answer("q_nat_cube", {"numerical_value": "49"})
        self.assertFalse(wrong_result["is_correct"])
        self.assertEqual(wrong_result["marks_obtained"], 0)
        drawing_result = verify_practice_answer(
            "q_subj_perspective",
            {"subjective_text": "My drawing is on paper."},
        )
        self.assertTrue(drawing_result["score_is_provisional"])
        self.assertIsNone(drawing_result["marks_obtained"])

    def test_mock_matches_official_counts_and_unlocks_again_after_three_days(self):
        tests = list_mock_tests(self.user["id"])
        self.assertEqual(len(tests), 2)
        test, next_paper = tests
        self.assertEqual(test["question_count"], 59)
        self.assertTrue(test["available"])
        self.assertFalse(next_paper["available"])
        self.assertFalse(next_paper["is_next_paper"])
        attempt = start_mock_test(test["id"], self.user["id"])
        self.assertEqual([len(section["questions"]) for section in attempt["sections"]], [57, 2])
        first_question_ids = {
            question["id"]
            for section in attempt["sections"]
            for question in section["questions"]
        }
        nat_question = next(q for q in attempt["sections"][0]["questions"] if q["question_type"] == "NAT")
        msq_question = next(q for q in attempt["sections"][0]["questions"] if q["question_type"] == "MSQ")

        result = submit_mock_test(attempt["attempt_id"], self.user["id"], {
            "answers": {
                nat_question["id"]: {"status": "ANSWERED", "numerical_value": "48"},
                msq_question["id"]: {
                    "status": "ANSWERED",
                    "selected_option_ids": ["q_msq_ortho_option_D"],
                },
            },
            "time_spent_seconds": 30,
        })
        self.assertEqual(result["total_score"], 3)
        self.assertEqual(result["subjective_questions_pending"], 2)
        self.assertTrue(result["score_is_provisional"])

        review = get_mock_test_results(attempt["attempt_id"], self.user["id"])
        self.assertEqual(len(review["question_solutions"]), 59)
        self.assertTrue(review["score_is_provisional"])
        locked_tests = list_mock_tests(self.user["id"])
        self.assertFalse(locked_tests[0]["available"])
        self.assertTrue(locked_tests[1]["is_next_paper"])
        self.assertFalse(locked_tests[1]["available"])
        self.assertIsNotNone(locked_tests[1]["next_available_at"])
        self.assertIn("next_available_at", start_mock_test(test["id"], self.user["id"]))

        conn = session.get_db_connection()
        try:
            conn.execute(
                "UPDATE test_attempts SET submitted_at = datetime('now', '-3 days') WHERE id = ?;",
                (attempt["attempt_id"],),
            )
            conn.commit()
        finally:
            conn.close()
        unlocked_tests = list_mock_tests(self.user["id"])
        self.assertTrue(unlocked_tests[1]["available"])
        self.assertFalse(unlocked_tests[0]["available"])
        second_attempt = start_mock_test(next_paper["id"], self.user["id"])
        self.assertNotIn("error", second_attempt)
        second_question_ids = {
            question["id"]
            for section in second_attempt["sections"]
            for question in section["questions"]
        }
        self.assertTrue(first_question_ids.isdisjoint(second_question_ids))
        self.assertEqual(
            [len(section["questions"]) for section in second_attempt["sections"]],
            [57, 2],
        )


if __name__ == "__main__":
    unittest.main()
