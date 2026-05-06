from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import List

from app.database import get_db
from app.models.task import Task
from app.schemas.task import TaskResponse

router = APIRouter(prefix="/api/v1/calendar", tags=["calendar"])


@router.get("/month")
def get_month_calendar(
    year: int = Query(..., description="Year"),
    month: int = Query(..., description="Month (1-12)"),
    db: Session = Depends(get_db),
):
    """Get all tasks for a specific month, grouped by day."""
    try:
        start_date = datetime(year, month, 1)
        if month == 12:
            end_date = datetime(year + 1, 1, 1)
        else:
            end_date = datetime(year, month + 1, 1)

        tasks = (
            db.query(Task)
            .filter(
                Task.status != "cancelled",
                Task.deleted_at.is_(None),
                Task.due_date >= start_date,
                Task.due_date < end_date,
            )
            .all()
        )

        # Group tasks by date
        calendar_data = {}
        for task in tasks:
            if task.due_date:
                date_key = task.due_date.strftime("%Y-%m-%d")
                if date_key not in calendar_data:
                    calendar_data[date_key] = []
                calendar_data[date_key].append(TaskResponse.model_validate(task))

        # Fill in all days of month
        days = []
        current_date = start_date
        while current_date < end_date:
            date_key = current_date.strftime("%Y-%m-%d")
            days.append(
                {"date": date_key, "tasks": calendar_data.get(date_key, [])}
            )
            current_date += timedelta(days=1)

        return {"days": days}

    except Exception as e:
        raise


@router.get("/week")
def get_week_calendar(
    start_date: str = Query(..., description="Start date (YYYY-MM-DD)"),
    db: Session = Depends(get_db),
):
    """Get tasks for a week starting from the given date."""
    try:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = start + timedelta(days=7)

        tasks = (
            db.query(Task)
            .filter(
                Task.status != "cancelled",
                Task.deleted_at.is_(None),
                Task.due_date >= start,
                Task.due_date < end,
            )
            .all()
        )

        # Group tasks by date
        calendar_data = {}
        for task in tasks:
            if task.due_date:
                date_key = task.due_date.strftime("%Y-%m-%d")
                if date_key not in calendar_data:
                    calendar_data[date_key] = []
                calendar_data[date_key].append(TaskResponse.model_validate(task))

        # Fill in all days of week
        days = []
        current_date = start
        for _ in range(7):
            date_key = current_date.strftime("%Y-%m-%d")
            days.append(
                {
                    "date": date_key,
                    "day_of_week": current_date.weekday(),
                    "tasks": calendar_data.get(date_key, []),
                }
            )
            current_date += timedelta(days=1)

        return {"week_start": start_date, "days": days}

    except Exception as e:
        raise
