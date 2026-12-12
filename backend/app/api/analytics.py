from typing import Dict, Any
from app.services.analytics_service import AnalyticsService

def get_dashboard_analytics(user_id: str) -> Dict[str, Any]:
    return AnalyticsService.get_student_dashboard_metrics(user_id)
