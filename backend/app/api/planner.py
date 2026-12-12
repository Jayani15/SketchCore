import uuid
import json
from typing import Dict, Any, List
from app.database.session import get_db

def get_study_planner_state(user_id: str) -> Dict[str, Any]:
    with get_db() as conn:
        plan = conn.execute("SELECT * FROM study_plans WHERE user_id = ? ORDER BY created_at DESC LIMIT 1;", (user_id,)).fetchone()
        goals = conn.execute("SELECT * FROM daily_goals WHERE user_id = ? ORDER BY is_completed ASC, rowid ASC;", (user_id,)).fetchall()

        parsed_plan = json.loads(plan["plan_json"]) if plan else {
            "target_exam": "UCEED 2027",
            "exam_date": "Check the official UCEED website",
            "days_remaining": None,
            "allocated_daily_hours": 3,
            "weekly_milestones": [
                {"week": "Week 1", "focus": "Spatial reasoning and visualisation", "status": "UPCOMING"},
                {"week": "Week 2", "focus": "Observation, practical knowledge and reasoning", "status": "UPCOMING"},
                {"week": "Week 3", "focus": "Language, creativity, environment and society", "status": "UPCOMING"},
                {"week": "Week 4", "focus": "Drawing, design aptitude and timed practice", "status": "UPCOMING"}
            ]
        }

        return {
            "plan": parsed_plan,
            "daily_goals": goals
        }

def toggle_daily_goal(goal_id: str, user_id: str) -> Dict[str, Any]:
    with get_db() as conn:
        goal = conn.execute("SELECT * FROM daily_goals WHERE id = ? AND user_id = ?;", (goal_id, user_id)).fetchone()
        if not goal:
            return {"error": "Goal not found"}
        new_status = 0 if goal["is_completed"] == 1 else 1
        conn.execute("UPDATE daily_goals SET is_completed = ? WHERE id = ?;", (new_status, goal_id))
        return {"id": goal_id, "is_completed": bool(new_status)}

def add_daily_goal(user_id: str, title: str, category: str) -> Dict[str, Any]:
    goal_id = str(uuid.uuid4())
    with get_db() as conn:
        conn.execute("""
            INSERT INTO daily_goals (id, user_id, title, category, target_date, is_completed)
            VALUES (?, ?, ?, ?, 'Today', 0);
        """, (goal_id, user_id, title, category))
        return {"id": goal_id, "title": title, "category": category, "is_completed": False}
