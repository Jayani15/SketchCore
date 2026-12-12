from fastapi import FastAPI, Depends, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional, Dict, Any
from pathlib import Path
from app.core.config import settings
from app.database.seed_data import seed_all
from app.api.auth import login_user, register_student, get_current_user_from_token
from app.api.syllabus import get_examinations, get_examination_syllabus, get_topic_detail, toggle_topic_progress
from app.api.practice import get_practice_questions, verify_practice_answer
from app.api.mock_tests import list_mock_tests, start_mock_test, heartbeat_save, submit_mock_test, get_mock_test_results
from app.api.ai_mentor import list_conversations, create_conversation, get_conversation_messages, send_chat_message
from app.api.planner import get_study_planner_state, toggle_daily_goal, add_daily_goal
from app.api.analytics import get_dashboard_analytics
from app.api.admin import admin_list_users, admin_create_user, admin_add_question, admin_ingest_knowledge_document

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="UCEED preparation, practice and full-length exam simulation",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup_event():
    seed_all()

def current_user(authorization: Optional[str] = Header(default=None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Authentication required")
    user = get_current_user_from_token(authorization.removeprefix("Bearer ").strip())
    if not user:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return user

def require_admin(user: Dict[str, Any] = Depends(current_user)):
    if user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin privileges required")
    return user

class LoginPayload(BaseModel):
    email: str
    password: str

class RegistrationPayload(BaseModel):
    full_name: str
    email: str
    password: str

class ConversationPayload(BaseModel):
    title: str = "Design Mentoring Session"

class ChatPayload(BaseModel):
    message: str
    exam_filter: Optional[str] = "UCEED"

class GoalPayload(BaseModel):
    title: str
    category: str = "PRACTICE"

@app.get("/api/health")
def health_check():
    return {"status": "healthy", "service": "PrepFaster FastAPI Backend", "version": "1.0.0"}

@app.get("/api/exams")
def read_exams():
    return {"success": True, "data": get_examinations()}

@app.get("/api/exams/{code}/syllabus")
def read_syllabus(code: str, user: Dict[str, Any] = Depends(current_user)):
    return {"success": True, "data": get_examination_syllabus(code, user["id"])}

@app.post("/api/auth/login")
def auth_login(payload: LoginPayload):
    result = login_user(payload.email, payload.password)
    if not result.get("success"):
        raise HTTPException(status_code=401, detail=result.get("error", "Invalid credentials"))
    return result

@app.post("/api/auth/register", status_code=201)
def auth_register(payload: RegistrationPayload, request: Request):
    client_ip = request.client.host if request.client else None
    forwarded_for = request.headers.get("x-forwarded-for")
    result = register_student(
        payload.email,
        payload.password,
        payload.full_name,
        client_ip,
        forwarded_for,
    )
    if not result.get("success"):
        raise HTTPException(
            status_code=result.get("status_code", 400),
            detail=result.get("error", "Could not create student account"),
        )
    return result

@app.get("/api/auth/me")
def auth_me(user: Dict[str, Any] = Depends(current_user)):
    return {"success": True, "data": user}

@app.get("/api/topics/{topic_id}")
def read_topic(topic_id: str, user: Dict[str, Any] = Depends(current_user)):
    result = get_topic_detail(topic_id, user["id"])
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return {"success": True, "data": result}

@app.post("/api/topics/{topic_id}/progress")
def update_topic_progress(topic_id: str, user: Dict[str, Any] = Depends(current_user)):
    return {"success": True, "data": toggle_topic_progress(topic_id, user["id"])}

@app.get("/api/practice/questions")
def read_practice_questions(exam_code: Optional[str] = None, topic_id: Optional[str] = None,
                            difficulty: Optional[str] = None, question_type: Optional[str] = None,
                            limit: int = 20, user: Dict[str, Any] = Depends(current_user)):
    return {"success": True, "data": get_practice_questions(exam_code, topic_id, difficulty, question_type, limit)}

@app.post("/api/practice/questions/{question_id}/verify")
def verify_practice(question_id: str, payload: Dict[str, Any], user: Dict[str, Any] = Depends(current_user)):
    result = verify_practice_answer(question_id, payload)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return {"success": True, "data": result}

@app.get("/api/mock-tests")
def read_mock_tests(user: Dict[str, Any] = Depends(current_user)):
    return {"success": True, "data": list_mock_tests(user["id"])}

@app.post("/api/mock-tests/{mock_test_id}/start")
def start_mock(mock_test_id: str, user: Dict[str, Any] = Depends(current_user)):
    result = start_mock_test(mock_test_id, user["id"])
    if "error" in result:
        raise HTTPException(status_code=429 if result.get("next_available_at") else 404, detail=result)
    return {"success": True, "data": result}

@app.post("/api/test-attempts/{attempt_id}/heartbeat-save")
def heartbeat(attempt_id: str, payload: Dict[str, Any], user: Dict[str, Any] = Depends(current_user)):
    result = heartbeat_save(attempt_id, user["id"], payload)
    if "error" in result:
        raise HTTPException(status_code=409, detail=result["error"])
    return {"success": True, "data": result}

@app.post("/api/test-attempts/{attempt_id}/submit")
def submit_attempt(attempt_id: str, payload: Dict[str, Any], user: Dict[str, Any] = Depends(current_user)):
    result = submit_mock_test(attempt_id, user["id"], payload)
    if "error" in result:
        raise HTTPException(status_code=409, detail=result["error"])
    return {"success": True, "data": result}

@app.get("/api/test-attempts/{attempt_id}/results")
def attempt_results(attempt_id: str, user: Dict[str, Any] = Depends(current_user)):
    result = get_mock_test_results(attempt_id, user["id"])
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return {"success": True, "data": result}

@app.get("/api/ai/conversations")
def read_conversations(user: Dict[str, Any] = Depends(current_user)):
    return {"success": True, "data": list_conversations(user["id"])}

@app.post("/api/ai/conversations")
def new_conversation(payload: ConversationPayload, user: Dict[str, Any] = Depends(current_user)):
    return {"success": True, "data": create_conversation(user["id"], payload.title)}

@app.get("/api/ai/conversations/{conversation_id}/messages")
def read_conversation(conversation_id: str, user: Dict[str, Any] = Depends(current_user)):
    return {"success": True, "data": get_conversation_messages(conversation_id, user["id"])}

@app.post("/api/ai/conversations/{conversation_id}/messages")
def send_message(conversation_id: str, payload: ChatPayload, user: Dict[str, Any] = Depends(current_user)):
    if not payload.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")
    if payload.exam_filter and payload.exam_filter.upper() != "UCEED":
        raise HTTPException(status_code=422, detail="PrepFaster supports UCEED preparation only")
    result = send_chat_message(conversation_id, user["id"], payload.message.strip(), payload.exam_filter)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return {"success": True, "data": result}

@app.get("/api/planner")
def read_planner(user: Dict[str, Any] = Depends(current_user)):
    return {"success": True, "data": get_study_planner_state(user["id"])}

@app.post("/api/planner/goals")
def create_goal(payload: GoalPayload, user: Dict[str, Any] = Depends(current_user)):
    return {"success": True, "data": add_daily_goal(user["id"], payload.title, payload.category)}

@app.post("/api/planner/goals/{goal_id}/toggle")
def toggle_goal(goal_id: str, user: Dict[str, Any] = Depends(current_user)):
    return {"success": True, "data": toggle_daily_goal(goal_id, user["id"])}

@app.get("/api/analytics/dashboard")
def read_dashboard(user: Dict[str, Any] = Depends(current_user)):
    return {"success": True, "data": get_dashboard_analytics(user["id"])}

@app.get("/api/admin/users")
def read_admin_users(user: Dict[str, Any] = Depends(require_admin)):
    return {"success": True, "data": admin_list_users()}

@app.post("/api/admin/users")
def add_admin_user(payload: Dict[str, Any], user: Dict[str, Any] = Depends(require_admin)):
    result = admin_create_user(payload)
    if "error" in result:
        raise HTTPException(
            status_code=result.get("status_code", 400),
            detail=result["error"],
        )
    return {"success": True, "data": result}

@app.post("/api/admin/questions")
def add_admin_question(payload: Dict[str, Any], user: Dict[str, Any] = Depends(require_admin)):
    return {"success": True, "data": admin_add_question(payload)}

@app.post("/api/admin/ai/ingest")
def ingest_admin_document(payload: Dict[str, Any], user: Dict[str, Any] = Depends(require_admin)):
    return {"success": True, "data": admin_ingest_knowledge_document(payload)}

FRONTEND_DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"

if (FRONTEND_DIST / "assets").exists():
    app.mount("/assets", StaticFiles(directory=str(FRONTEND_DIST / "assets")), name="assets")

@app.get("/{full_path:path}", include_in_schema=False)
def serve_spa(full_path: str):
    index_file = FRONTEND_DIST / "index.html"
    if not index_file.exists():
        raise HTTPException(status_code=404, detail="Frontend build not found")

    requested_file = FRONTEND_DIST / full_path
    if full_path and requested_file.is_file():
        return FileResponse(requested_file)
    return FileResponse(index_file)
