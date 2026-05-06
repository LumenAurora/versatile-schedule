import pytest
from app.services.task_service import TaskService
from app.models.task import Task
from datetime import datetime, timedelta


class TestTaskService:
    """Tests for TaskService."""

    def test_create_task(self, db_session):
        """Test creating a new task."""
        service = TaskService(db_session)
        task_data = {
            "title": "New Task",
            "description": "Test description",
            "is_urgent": True,
            "is_important": True,
        }
        task = service.create_task(task_data)

        assert task.title == "New Task"
        assert task.description == "Test description"
        assert task.is_urgent == True
        assert task.is_important == True
        assert task.priority == 4  # Q1: Urgent + Important
        assert task.status == "pending"

    def test_create_task_q2(self, db_session):
        """Test creating Q2 task (Important, Not Urgent)."""
        service = TaskService(db_session)
        task_data = {
            "title": "Q2 Task",
            "is_urgent": False,
            "is_important": True,
        }
        task = service.create_task(task_data)
        assert task.priority == 2  # Q2

    def test_create_task_q3(self, db_session):
        """Test creating Q3 task (Urgent, Not Important)."""
        service = TaskService(db_session)
        task_data = {
            "title": "Q3 Task",
            "is_urgent": True,
            "is_important": False,
        }
        task = service.create_task(task_data)
        assert task.priority == 3  # Q3

    def test_create_task_q4(self, db_session):
        """Test creating Q4 task (Not Urgent, Not Important)."""
        service = TaskService(db_session)
        task_data = {
            "title": "Q4 Task",
            "is_urgent": False,
            "is_important": False,
        }
        task = service.create_task(task_data)
        assert task.priority == 1  # Q4

    def test_get_task_by_id(self, db_session, sample_task):
        """Test getting a task by ID."""
        service = TaskService(db_session)
        task = service.get_task_by_id(sample_task.id)
        assert task is not None
        assert task.id == sample_task.id
        assert task.title == "Test Task"

    def test_update_task(self, db_session, sample_task):
        """Test updating task fields."""
        service = TaskService(db_session)
        updated = service.update_task(
            sample_task.id, {"title": "Updated Title"}
        )

        assert updated.title == "Updated Title"
        assert updated.version == 2  # Version incremented

    def test_complete_task(self, db_session, sample_task):
        """Test marking task as completed."""
        service = TaskService(db_session)
        completed = service.complete_task(sample_task.id)

        assert completed.status == "completed"
        assert completed.completed_at is not None

    def test_delete_task_soft_delete(self, db_session, sample_task):
        """Test soft delete sets deleted_at."""
        service = TaskService(db_session)
        result = service.delete_task(sample_task.id)

        assert result == True
        deleted_task = (
            db_session.query(Task).filter(Task.id == sample_task.id).first()
        )
        assert deleted_task.deleted_at is not None
        assert deleted_task.status == "cancelled"

    def test_get_tasks_with_filters(self, db_session, sample_tasks):
        """Test getting tasks with status filter."""
        service = TaskService(db_session)
        tasks, total = service.get_tasks(status="pending")

        assert total == 3  # Only pending tasks
        assert all(task.status == "pending" for task in tasks)

    def test_eisenhower_classification(self):
        """Test priority calculation based on urgent/important."""
        service = TaskService(None)  # Don't need DB for this

        # Q1: Urgent + Important
        assert service._calculate_priority(True, True) == 4
        # Q3: Urgent + Not Important
        assert service._calculate_priority(True, False) == 3
        # Q2: Not Urgent + Important
        assert service._calculate_priority(False, True) == 2
        # Q4: Neither
        assert service._calculate_priority(False, False) == 1

    def test_uncomplete_task(self, db_session, sample_task):
        """Test undoing task completion - restore to pending."""
        service = TaskService(db_session)

        # First complete the task
        completed = service.complete_task(sample_task.id)
        assert completed.status == "completed"
        assert completed.completed_at is not None

        # Then uncomplete it
        restored = service.uncomplete_task(sample_task.id)
        assert restored.status == "pending"
        assert restored.completed_at is None

    def test_uncomplete_non_completed_task(self, db_session, sample_task):
        """Test that uncompleting a non-completed task returns None."""
        service = TaskService(db_session)
        result = service.uncomplete_task(sample_task.id)
        assert result is None

    def test_completed_task_excluded_from_active(self, db_session):
        """Test that completed tasks are excluded from active task list."""
        service = TaskService(db_session)

        # Create pending and completed tasks
        pending = service.create_task({"title": "Pending", "is_urgent": True})
        completed = service.create_task({"title": "Completed", "is_urgent": True})
        service.complete_task(completed.id)

        # Get only pending tasks
        tasks, total = service.get_tasks(status="pending")
        assert len(tasks) == 1
        assert tasks[0].id == pending.id

        # Get only completed tasks
        completed_tasks, total = service.get_tasks(status="completed")
        assert len(completed_tasks) == 1
        assert completed_tasks[0].id == completed.id
