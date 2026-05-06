import pytest
from datetime import datetime, timedelta, timezone
from app.services.notification_service import NotificationService
from app.models.task import Task


class TestNotificationService:
    """Tests for NotificationService."""

    def test_check_upcoming_tasks(self, db_session):
        """Test finding tasks due within reminder window."""
        # Create task due in 15 minutes
        upcoming_task = Task(
            title="Upcoming Task",
            status="pending",
            due_date=datetime.now(timezone.utc) + timedelta(minutes=15),
            is_urgent=True,
            is_important=True,
            priority=4,
        )
        db_session.add(upcoming_task)

        # Create task due in 2 hours (outside window)
        distant_task = Task(
            title="Distant Task",
            status="pending",
            due_date=datetime.now(timezone.utc) + timedelta(hours=2),
            is_urgent=False,
            is_important=False,
            priority=1,
        )
        db_session.add(distant_task)
        db_session.commit()

        service = NotificationService(db_session)
        upcoming = service.check_upcoming_tasks(minutes_ahead=30)

        assert any(t.id == upcoming_task.id for t in upcoming)
        assert not any(t.id == distant_task.id for t in upcoming)

    def test_get_today_todos(self, db_session):
        """Test getting today's todo tasks."""
        today = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)

        # Create task due today
        today_task = Task(
            title="Today's Task",
            status="pending",
            due_date=today + timedelta(hours=10),
            is_urgent=True,
            is_important=True,
            priority=4,
        )
        db_session.add(today_task)

        # Create task due tomorrow
        tomorrow_task = Task(
            title="Tomorrow's Task",
            status="pending",
            due_date=today + timedelta(days=1),
            is_urgent=False,
            is_important=False,
            priority=1,
        )
        db_session.add(tomorrow_task)
        db_session.commit()

        service = NotificationService(db_session)
        todos = service.get_today_todos()

        assert any(t.id == today_task.id for t in todos)
        assert not any(t.id == tomorrow_task.id for t in todos)
import pytest
from datetime import datetime, timedelta, timezone
from app.services.notification_service import NotificationService
from app.models.task import Task


class TestNotificationService:
    """Tests for NotificationService."""

    def test_check_upcoming_tasks(self, db_session):
        """Test finding tasks due within reminder window."""
        # Create task due in 15 minutes
        upcoming_task = Task(
            title="Upcoming Task",
            status="pending",
            due_date=datetime.now(timezone.utc) + timedelta(minutes=15),
            is_urgent=True,
            is_important=True,
            priority=4,
        )
        db_session.add(upcoming_task)

        # Create task due in 2 hours (outside window)
        distant_task = Task(
            title="Distant Task",
            status="pending",
            due_date=datetime.now(timezone.utc) + timedelta(hours=2),
            is_urgent=False,
            is_important=False,
            priority=1,
        )
        db_session.add(distant_task)
        db_session.commit()

        service = NotificationService(db_session)
        upcoming = service.check_upcoming_tasks(minutes_ahead=30)

        assert any(t.id == upcoming_task.id for t in upcoming)
        assert not any(t.id == distant_task.id for t in upcoming)

    def test_get_today_todos(self, db_session):
        """Test getting today's todo tasks."""
        today = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)

        # Create task due today
        today_task = Task(
            title="Today's Task",
            status="pending",
            due_date=today + timedelta(hours=10),
            is_urgent=True,
            is_important=True,
            priority=4,
        )
        db_session.add(today_task)

        # Create task due tomorrow
        tomorrow_task = Task(
            title="Tomorrow's Task",
            status="pending",
            due_date=today + timedelta(days=1),
            is_urgent=False,
            is_important=False,
            priority=1,
        )
        db_session.add(tomorrow_task)
        db_session.commit()

        service = NotificationService(db_session)
        todos = service.get_today_todos()

        assert any(t.id == today_task.id for t in todos)
        assert not any(t.id == tomorrow_task.id for t in todos)

    def test_send_browser_notification(self, db_session):
        """Test browser notification format."""
        task = Task(
            title="Test Task",
            due_date=datetime.now(timezone.utc) + timedelta(hours=1),
        )
        db_session.add(task)
        db_session.commit()

        service = NotificationService(db_session)
        notification = service.send_browser_notification(task)

        assert notification["type"] == "browser"
        assert "Test Task" in notification["title"]
        assert notification["task_id"] == task.id

    def test_check_upcoming_tasks_excludes_completed(self, db_session):
        """Test that completed tasks are excluded from upcoming."""
        completed_task = Task(
            title="Completed Task",
            status="completed",
            due_date=datetime.now(timezone.utc) + timedelta(minutes=15),
            completed_at=datetime.now(timezone.utc),
            priority=4,
        )
        db_session.add(completed_task)
        db_session.commit()

        service = NotificationService(db_session)
        upcoming = service.check_upcoming_tasks()

        assert len(upcoming) == 0

    def test_check_upcoming_tasks_excludes_deleted(self, db_session):
        """Test that deleted tasks are excluded from upcoming."""
        deleted_task = Task(
            title="Deleted Task",
            status="cancelled",
            due_date=datetime.now(timezone.utc) + timedelta(minutes=15),
            deleted_at=datetime.now(timezone.utc),
            priority=1,
        )
        db_session.add(deleted_task)
        db_session.commit()

        service = NotificationService(db_session)
        upcoming = service.check_upcoming_tasks()

        assert len(upcoming) == 0
import pytest
from datetime import datetime, timedelta, timezone
from app.services.notification_service import NotificationService
from app.models.task import Task


class TestNotificationService:
    """Tests for NotificationService."""

    def test_check_upcoming_tasks(self, db_session):
        """Test finding tasks due within reminder window."""
        upcoming_task = Task(
            title="Upcoming Task",
            status="pending",
            due_date=datetime.now(timezone.utc) + timedelta(minutes=15),
            is_urgent=True,
            is_important=True,
            priority=4,
        )
        db_session.add(upcoming_task)

        distant_task = Task(
            title="Distant Task",
            status="pending",
            due_date=datetime.now(timezone.utc) + timedelta(hours=2),
            is_urgent=False,
            is_important=False,
            priority=1,
        )
        db_session.add(distant_task)
        db_session.commit()

        service = NotificationService(db_session)
        upcoming = service.check_upcoming_tasks(minutes_ahead=30)

        assert any(t.id == upcoming_task.id for t in upcoming)
        assert not any(t.id == distant_task.id for t in upcoming)

    def test_get_today_todos(self, db_session):
        """Test getting today's todo tasks."""
        today = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)

        today_task = Task(
            title="Today's Task",
            status="pending",
            due_date=today + timedelta(hours=10),
            is_urgent=True,
            is_important=True,
            priority=4,
        )
        db_session.add(today_task)

        tomorrow_task = Task(
            title="Tomorrow's Task",
            status="pending",
            due_date=today + timedelta(days=1),
            is_urgent=False,
            is_important=False,
            priority=1,
        )
        db_session.add(tomorrow_task)
        db_session.commit()

        service = NotificationService(db_session)
        todos = service.get_today_todos()

        assert any(t.id == today_task.id for t in todos)
        assert not any(t.id == tomorrow_task.id for t in todos)
