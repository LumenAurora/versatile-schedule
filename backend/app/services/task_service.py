from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from datetime import datetime, timezone
from typing import List, Optional
from app.models.task import Task
from app.models.category import Category
from app.utils.logger import logger


class TaskService:
    """Service for task operations."""

    def __init__(self, db: Session):
        self.db = db

    def create_task(self, task_data: dict) -> Task:
        """Create a new task."""
        try:
            # Calculate priority
            is_urgent = task_data.get("is_urgent", False)
            is_important = task_data.get("is_important", False)
            priority = self._calculate_priority(is_urgent, is_important)

            task = Task(
                title=task_data["title"],
                description=task_data.get("description"),
                category_id=task_data.get("category_id"),
                is_urgent=is_urgent,
                is_important=is_important,
                status="pending",
                due_date=task_data.get("due_date"),
                start_date=task_data.get("start_date"),
                recurrence_rule=task_data.get("recurrence_rule"),
                tags=task_data.get("tags"),
                estimated_minutes=task_data.get("estimated_minutes"),
                priority=priority,
                version=1,
            )

            self.db.add(task)
            self.db.commit()
            self.db.refresh(task)

            logger.info(f"Task created: {task.id} - {task.title}")
            return task

        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to create task: {e}")
            raise

    def get_tasks(
        self,
        status: Optional[str] = None,
        category_id: Optional[int] = None,
        is_urgent: Optional[bool] = None,
        is_important: Optional[bool] = None,
        due_date_from: Optional[datetime] = None,
        due_date_to: Optional[datetime] = None,
        page: int = 1,
        limit: int = 50,
    ) -> tuple[List[Task], int]:
        """Get tasks with filters."""
        try:
            query = self.db.query(Task).filter(Task.deleted_at.is_(None))

            if status:
                query = query.filter(Task.status == status)
            if category_id:
                query = query.filter(Task.category_id == category_id)
            if is_urgent is not None:
                query = query.filter(Task.is_urgent == is_urgent)
            if is_important is not None:
                query = query.filter(Task.is_important == is_important)
            if due_date_from:
                query = query.filter(Task.due_date >= due_date_from)
            if due_date_to:
                query = query.filter(Task.due_date <= due_date_to)

            total = query.count()
            tasks = (
                query.order_by(Task.priority.desc(), Task.due_date.asc())
                .offset((page - 1) * limit)
                .limit(limit)
                .all()
            )

            return tasks, total

        except Exception as e:
            logger.error(f"Failed to get tasks: {e}")
            raise

    def get_task_by_id(self, task_id: int) -> Optional[Task]:
        """Get a single task by ID."""
        try:
            task = (
                self.db.query(Task)
                .filter(Task.id == task_id, Task.deleted_at.is_(None))
                .first()
            )
            return task
        except Exception as e:
            logger.error(f"Failed to get task {task_id}: {e}")
            raise

    def update_task(self, task_id: int, update_data: dict) -> Optional[Task]:
        """Update a task."""
        try:
            task = self.get_task_by_id(task_id)
            if not task:
                return None

            # Update fields
            for key, value in update_data.items():
                if value is not None and hasattr(task, key):
                    setattr(task, key, value)

            # Recalculate priority if urgent/important changed
            if "is_urgent" in update_data or "is_important" in update_data:
                task.priority = self._calculate_priority(
                    task.is_urgent, task.is_important
                )

            # Increment version
            task.version += 1
            task.updated_at = datetime.now(timezone.utc)

            self.db.commit()
            self.db.refresh(task)

            logger.info(f"Task updated: {task.id}")
            return task

        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to update task {task_id}: {e}")
            raise

    def delete_task(self, task_id: int) -> bool:
        """Soft delete a task."""
        try:
            task = self.get_task_by_id(task_id)
            if not task:
                return False

            task.deleted_at = datetime.now(timezone.utc)
            task.status = "cancelled"
            task.version += 1

            self.db.commit()
            logger.info(f"Task deleted: {task_id}")
            return True

        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to delete task {task_id}: {e}")
            raise

    def complete_task(self, task_id: int) -> Optional[Task]:
        """Mark a task as completed - moves to completed box."""
        try:
            task = self.get_task_by_id(task_id)
            if not task:
                return None

            task.status = "completed"
            task.completed_at = datetime.now(timezone.utc)
            task.version += 1

            self.db.commit()
            self.db.refresh(task)

            logger.info(f"Task completed and moved to completed box: {task_id}")
            return task

        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to complete task {task_id}: {e}")
            raise

    def uncomplete_task(self, task_id: int) -> Optional[Task]:
        """Undo task completion - move back to pending and restore to matrix."""
        try:
            task = self.get_task_by_id(task_id)
            if not task:
                return None

            if task.status != "completed":
                logger.warning(f"Task {task_id} is not completed, cannot uncomplete")
                return None

            # Restore to pending status
            task.status = "pending"
            task.completed_at = None
            task.version += 1

            self.db.commit()
            self.db.refresh(task)

            logger.info(f"Task uncompleted and restored to matrix: {task_id}")
            return task

        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to uncomplete task {task_id}: {e}")
            raise

    def _calculate_priority(self, is_urgent: bool, is_important: bool) -> int:
        """Calculate task priority based on Eisenhower Matrix."""
        if is_urgent and is_important:
            return 4  # Q1: Do First
        elif is_urgent and not is_important:
            return 3  # Q3: Delegate
        elif not is_urgent and is_important:
            return 2  # Q2: Schedule
        else:
            return 1  # Q4: Eliminate
