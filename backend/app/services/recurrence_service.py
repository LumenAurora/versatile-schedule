from datetime import datetime, timedelta
from typing import List, Optional, Dict
from sqlalchemy.orm import Session
from app.models.task import Task
from app.utils.logger import logger
import re


class RecurrenceService:
    """Service for handling recurring tasks."""

    def __init__(self, db: Session):
        self.db = db

    @staticmethod
    def parse_recurrence_rule(rule: str) -> Dict:
        """
        Parse iCal RRULE format.

        Supported formats:
        - RRULE:FREQ=DAILY;INTERVAL=1
        - RRULE:FREQ=WEEKLY;BYDAY=MO,WE,FR
        - RRULE:FREQ=MONTHLY;BYMONTHDAY=1
        """
        if not rule or not rule.startswith("RRULE:"):
            raise ValueError(f"Invalid recurrence rule: {rule}")

        rule_content = rule.replace("RRULE:", "")
        parts = rule_content.split(";")
        parsed = {}

        for part in parts:
            key, value = part.split("=")
            if key == "FREQ":
                parsed["frequency"] = value.lower()
            elif key == "INTERVAL":
                parsed["interval"] = int(value)
            elif key == "BYDAY":
                parsed["by_day"] = value.split(",")
            elif key == "BYMONTHDAY":
                parsed["by_month_day"] = int(value)

        return parsed

    def generate_next_instances(
        self, parent_task: Task, count: int = 5
    ) -> List[Task]:
        """Generate next N instances of a recurring task."""
        try:
            rule = self.parse_recurrence_rule(parent_task.recurrence_rule)
            frequency = rule.get("frequency", "daily")
            interval = rule.get("interval", 1)

            instances = []
            last_date = parent_task.due_date or datetime.utcnow()

            for _ in range(count):
                next_date = self._calculate_next_date(last_date, frequency, interval, rule)

                instance = Task(
                    title=parent_task.title,
                    description=parent_task.description,
                    category_id=parent_task.category_id,
                    is_urgent=parent_task.is_urgent,
                    is_important=parent_task.is_important,
                    status="pending",
                    due_date=next_date,
                    start_date=next_date,
                    recurrence_parent_id=parent_task.id,
                    is_recurring_instance=True,
                    priority=parent_task.priority,
                    tags=parent_task.tags,
                    estimated_minutes=parent_task.estimated_minutes,
                    version=1,
                )
                instances.append(instance)
                last_date = next_date

            return instances

        except Exception as e:
            logger.error(f"Failed to generate recurring instances: {e}")
            raise

    def complete_recurring_task(self, task_id: int) -> Optional[Task]:
        """
        When completing a recurring instance, generate the next instance.
        """
        try:
            task = self.db.query(Task).filter(Task.id == task_id).first()
            if not task:
                return None

            # Mark current instance as completed
            task.status = "completed"
            task.completed_at = datetime.utcnow()

            # Generate next instance if this is a recurring task
            if task.recurrence_parent_id or task.recurrence_rule:
                parent_id = task.recurrence_parent_id or task.id
                parent = self.db.query(Task).filter(Task.id == parent_id).first()

                if parent and parent.recurrence_rule:
                    next_instances = self.generate_next_instances(parent, count=1)
                    if next_instances:
                        self.db.add(next_instances[0])

            self.db.commit()
            logger.info(f"Recurring task completed: {task_id}")
            return task

        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to complete recurring task {task_id}: {e}")
            raise

    def _calculate_next_date(
        self,
        current_date: datetime,
        frequency: str,
        interval: int,
        rule: Dict,
    ) -> datetime:
        """Calculate the next occurrence date based on recurrence rule."""
        if frequency == "daily":
            return current_date + timedelta(days=interval)

        elif frequency == "weekly":
            return current_date + timedelta(weeks=interval)

        elif frequency == "monthly":
            # Simple month addition (doesn't handle edge cases perfectly)
            month = current_date.month + interval
            year = current_date.year
            if month > 12:
                year += month // 12
                month = month % 12
            day = min(rule.get("by_month_day", current_date.day), 28)  # Safe fallback
            return current_date.replace(year=year, month=month, day=day)

        elif frequency == "yearly":
            return current_date.replace(year=current_date.year + interval)

        else:
            raise ValueError(f"Unsupported frequency: {frequency}")
