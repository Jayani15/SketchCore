import os
import sys
import json
import urllib.parse
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import mimetypes

# Add app to path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from app.database.seed_data import seed_all
from app.core.config import settings
from app.api.auth import login_user, register_student, get_current_user_from_token
from app.api.syllabus import get_examinations, get_examination_syllabus, get_topic_detail, toggle_topic_progress
from app.api.practice import get_practice_questions, verify_practice_answer
from app.api.mock_tests import list_mock_tests, start_mock_test, heartbeat_save, submit_mock_test, get_mock_test_results
from app.api.ai_mentor import list_conversations, create_conversation, get_conversation_messages, send_chat_message
from app.api.planner import get_study_planner_state, toggle_daily_goal, add_daily_goal
from app.api.analytics import get_dashboard_analytics
from app.api.admin import admin_list_users, admin_create_user, admin_add_question, admin_ingest_knowledge_document

FRONTEND_DIST = os.path.join(os.path.dirname(BASE_DIR), "frontend", "dist")

class PrepFasterHTTPHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        origin = self.headers.get("Origin")
        if origin:
            self.send_header("Vary", "Origin")
            if origin in settings.CORS_ORIGINS:
                self.send_header("Access-Control-Allow-Origin", origin)
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, PATCH, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization, X-Requested-With")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def _get_auth_user(self):
        auth_header = self.headers.get("Authorization", "")
        if auth_header.startswith("Bearer "):
            token = auth_header.split(" ")[1]
            return get_current_user_from_token(token)
        return None

    def _send_json(self, data, status_code=200):
        response_bytes = json.dumps(data).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(response_bytes)))
        self.end_headers()
        self.wfile.write(response_bytes)

    def _parse_body(self):
        content_len = int(self.headers.get('Content-Length', 0))
        if content_len == 0:
            return {}
        body = self.rfile.read(content_len).decode('utf-8')
        try:
            return json.loads(body)
        except Exception:
            return {}

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        query = urllib.parse.parse_qs(parsed.query)

        # Health Check
        if path == "/api/health":
            return self._send_json({"status": "healthy", "service": "PrepFaster API", "version": "1.0.0"})

        # Auth Me
        if path == "/api/auth/me":
            user = self._get_auth_user()
            if not user:
                return self._send_json({"error": "Unauthorized"}, 401)
            return self._send_json({"success": True, "data": user})

        # Examinations List
        if path == "/api/exams":
            return self._send_json({"success": True, "data": get_examinations()})

        # Examination Syllabus (e.g. /api/exams/UCEED/syllabus)
        if path.startswith("/api/exams/") and path.endswith("/syllabus"):
            parts = path.split("/")
            exam_code = parts[3]
            user = self._get_auth_user()
            if not user:
                return self._send_json({"error": "Authentication required"}, 401)
            user_id = user["id"]
            res = get_examination_syllabus(exam_code, user_id)
            return self._send_json({"success": True, "data": res})

        # Topic Detail (/api/topics/<id>)
        if path.startswith("/api/topics/"):
            topic_id = path.split("/")[3]
            user = self._get_auth_user()
            if not user:
                return self._send_json({"error": "Authentication required"}, 401)
            user_id = user["id"]
            res = get_topic_detail(topic_id, user_id)
            return self._send_json({"success": True, "data": res})

        # Practice Questions
        if path == "/api/practice/questions":
            if not self._get_auth_user():
                return self._send_json({"error": "Authentication required"}, 401)
            exam_code = query.get("exam_code", [None])[0]
            topic_id = query.get("topic_id", [None])[0]
            difficulty = query.get("difficulty", [None])[0]
            q_type = query.get("question_type", [None])[0]
            limit = int(query.get("limit", [20])[0])
            res = get_practice_questions(exam_code, topic_id, difficulty, q_type, limit)
            return self._send_json({"success": True, "data": res})

        # Mock Tests List
        if path == "/api/mock-tests":
            user = self._get_auth_user()
            if not user:
                return self._send_json({"error": "Authentication required"}, 401)
            return self._send_json({"success": True, "data": list_mock_tests(user["id"])})

        # Mock Test Results
        if path.startswith("/api/test-attempts/") and path.endswith("/results"):
            parts = path.split("/")
            attempt_id = parts[3]
            user = self._get_auth_user()
            if not user:
                return self._send_json({"error": "Authentication required"}, 401)
            user_id = user["id"]
            res = get_mock_test_results(attempt_id, user_id)
            if "error" in res:
                return self._send_json({"detail": res["error"]}, 404)
            return self._send_json({"success": True, "data": res})

        # AI Conversations
        if path == "/api/ai/conversations":
            user = self._get_auth_user()
            user_id = user["id"] if user else ""
            return self._send_json({"success": True, "data": list_conversations(user_id)})

        # AI Conversation Messages
        if path.startswith("/api/ai/conversations/") and path.endswith("/messages"):
            conv_id = path.split("/")[4]
            user = self._get_auth_user()
            user_id = user["id"] if user else ""
            return self._send_json({"success": True, "data": get_conversation_messages(conv_id, user_id)})

        # Study Planner State
        if path == "/api/planner":
            user = self._get_auth_user()
            user_id = user["id"] if user else ""
            return self._send_json({"success": True, "data": get_study_planner_state(user_id)})

        # Dashboard Analytics
        if path == "/api/analytics/dashboard":
            user = self._get_auth_user()
            user_id = user["id"] if user else ""
            return self._send_json({"success": True, "data": get_dashboard_analytics(user_id)})

        # Admin User List
        if path == "/api/admin/users":
            user = self._get_auth_user()
            if not user or user.get("role") != "admin":
                return self._send_json({"error": "Admin privileges required"}, 403)
            return self._send_json({"success": True, "data": admin_list_users()})

        # Static SPA File Serving (Frontend)
        if not path.startswith("/api"):
            safe_path = path.lstrip("/")
            file_path = os.path.join(FRONTEND_DIST, safe_path)
            if os.path.exists(file_path) and os.path.isfile(file_path):
                mime, _ = mimetypes.guess_type(file_path)
                with open(file_path, "rb") as f:
                    content = f.read()
                self.send_response(200)
                self.send_header("Content-Type", mime or "text/html")
                self.send_header("Content-Length", str(len(content)))
                self.end_headers()
                return self.wfile.write(content)
            else:
                # SPA Fallback to index.html
                index_path = os.path.join(FRONTEND_DIST, "index.html")
                if os.path.exists(index_path):
                    with open(index_path, "rb") as f:
                        content = f.read()
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html")
                    self.send_header("Content-Length", str(len(content)))
                    self.end_headers()
                    return self.wfile.write(content)

        return self._send_json({"error": "Endpoint not found", "path": path}, 404)

    def do_POST(self):
        path = urllib.parse.urlparse(self.path).path
        payload = self._parse_body()

        # Auth Login
        if path == "/api/auth/login":
            email = payload.get("email", "")
            password = payload.get("password", "")
            res = login_user(email, password)
            status = 200 if res.get("success") else 401
            return self._send_json(res, status)

        # Student Registration
        if path == "/api/auth/register":
            res = register_student(
                payload.get("email"),
                payload.get("password"),
                payload.get("full_name"),
                self.client_address[0],
                self.headers.get("X-Forwarded-For"),
            )
            status = 201 if res.get("success") else res.get("status_code", 400)
            return self._send_json(res, status)

        # Toggle Topic Progress
        if path.startswith("/api/topics/") and path.endswith("/progress"):
            topic_id = path.split("/")[3]
            user = self._get_auth_user()
            if not user:
                return self._send_json({"error": "Unauthorized"}, 401)
            res = toggle_topic_progress(topic_id, user["id"])
            return self._send_json({"success": True, "data": res})

        # Verify Practice Answer
        if path.startswith("/api/practice/questions/") and path.endswith("/verify"):
            if not self._get_auth_user():
                return self._send_json({"error": "Authentication required"}, 401)
            question_id = path.split("/")[4]
            res = verify_practice_answer(question_id, payload)
            if "error" in res:
                return self._send_json({"detail": res["error"]}, 404)
            return self._send_json({"success": True, "data": res})

        # Start Mock Test
        if path.startswith("/api/mock-tests/") and path.endswith("/start"):
            mock_test_id = path.split("/")[3]
            user = self._get_auth_user()
            if not user:
                return self._send_json({"error": "Unauthorized"}, 401)
            res = start_mock_test(mock_test_id, user["id"])
            if "error" in res:
                status_code = 429 if res.get("next_available_at") else 404
                return self._send_json({"detail": res}, status_code)
            return self._send_json({"success": True, "data": res})

        # Heartbeat Save
        if path.startswith("/api/test-attempts/") and path.endswith("/heartbeat-save"):
            attempt_id = path.split("/")[3]
            user = self._get_auth_user()
            if not user:
                return self._send_json({"error": "Unauthorized"}, 401)
            res = heartbeat_save(attempt_id, user["id"], payload)
            if "error" in res:
                return self._send_json({"detail": res["error"]}, 409)
            return self._send_json({"success": True, "data": res})

        # Submit Mock Test
        if path.startswith("/api/test-attempts/") and path.endswith("/submit"):
            attempt_id = path.split("/")[3]
            user = self._get_auth_user()
            if not user:
                return self._send_json({"error": "Unauthorized"}, 401)
            res = submit_mock_test(attempt_id, user["id"], payload)
            if "error" in res:
                return self._send_json({"detail": res["error"]}, 409)
            return self._send_json({"success": True, "data": res})

        # Create AI Conversation
        if path == "/api/ai/conversations":
            user = self._get_auth_user()
            if not user:
                return self._send_json({"error": "Unauthorized"}, 401)
            title = payload.get("title", "Design Mentoring Session")
            res = create_conversation(user["id"], title)
            return self._send_json({"success": True, "data": res})

        # Send AI Message
        if path.startswith("/api/ai/conversations/") and path.endswith("/messages"):
            conv_id = path.split("/")[4]
            user = self._get_auth_user()
            if not user:
                return self._send_json({"error": "Unauthorized"}, 401)
            msg = payload.get("message", "")
            exam = payload.get("exam_filter")
            res = send_chat_message(conv_id, user["id"], msg, exam)
            return self._send_json({"success": True, "data": res})

        # Add Daily Goal
        if path == "/api/planner/goals":
            user = self._get_auth_user()
            if not user:
                return self._send_json({"error": "Unauthorized"}, 401)
            title = payload.get("title", "New Goal")
            category = payload.get("category", "PRACTICE")
            res = add_daily_goal(user["id"], title, category)
            return self._send_json({"success": True, "data": res})

        # Toggle Daily Goal
        if path.startswith("/api/planner/goals/") and path.endswith("/toggle"):
            goal_id = path.split("/")[4]
            user = self._get_auth_user()
            if not user:
                return self._send_json({"error": "Unauthorized"}, 401)
            res = toggle_daily_goal(goal_id, user["id"])
            return self._send_json({"success": True, "data": res})

        # Admin: Add User
        if path == "/api/admin/users":
            user = self._get_auth_user()
            if not user or user.get("role") != "admin":
                return self._send_json({"error": "Admin privileges required"}, 403)
            res = admin_create_user(payload)
            if "error" in res:
                status = res.get("status_code", 400)
                return self._send_json({"error": res["error"]}, status)
            return self._send_json({"success": True, "data": res})

        # Admin: Add Question
        if path == "/api/admin/questions":
            user = self._get_auth_user()
            if not user or user.get("role") != "admin":
                return self._send_json({"error": "Admin privileges required"}, 403)
            res = admin_add_question(payload)
            return self._send_json({"success": True, "data": res})

        # Admin: Ingest Knowledge
        if path == "/api/admin/ai/ingest":
            user = self._get_auth_user()
            if not user or user.get("role") != "admin":
                return self._send_json({"error": "Admin privileges required"}, 403)
            res = admin_ingest_knowledge_document(payload)
            return self._send_json({"success": True, "data": res})

        return self._send_json({"error": "Endpoint not found"}, 404)

def run(port=8000):
    print("Initializing PrepFaster Database & Seed Data...")
    seed_all()
    server_address = ('', port)
    httpd = ThreadingHTTPServer(server_address, PrepFasterHTTPHandler)
    print(f"PrepFaster Unified Server listening on http://localhost:{port}")
    print(f"Interactive Web Application available at http://localhost:{port}")
    print(f"API Health Endpoint: http://localhost:{port}/api/health")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping PrepFaster Server.")
        httpd.server_close()

if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else int(os.getenv("PORT", "8000"))
    run(port)
