from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.analytics_service import AnalyticsService
from app.services.notification_service import NotificationService
from app.schemas.task import TaskResponse

router = APIRouter(prefix="/api/v1/dashboard", tags=["dashboard"])


@router.get("/overview")
def get_dashboard_overview(db: Session = Depends(get_db)):
    """Get dashboard overview statistics."""
    service = AnalyticsService(db)
    return service.get_dashboard_overview()


@router.get("/todos")
def get_today_todos(db: Session = Depends(get_db)):
    """Get today's todo reminders."""
    service = NotificationService(db)
    todos = service.get_today_todos()
    return [TaskResponse.model_validate(task) for task in todos]
