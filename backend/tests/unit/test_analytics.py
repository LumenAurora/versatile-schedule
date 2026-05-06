import pytest
from datetime import datetime, timedelta, timezone
from app.services.analytics_service import AnalyticsService
from app.models.task import Task
from app.models.category import Category


class TestAnalyticsService:
    """Tests for AnalyticsService."""

    def test_completion_rate_calculation(self, db_session):
        """Test completion rate calculation."""
        # Create 10 tasks, 7 completed
        for i in range(10):
            task = Task(
                title=f"Task {i}",
                status="completed" if i < 7 else "pending",
                created_at=datetime.now(timezone.utc) - timedelta(days=i),
                completed_at=datetime.now(timezone.utc) if i < 7 else None,
                priority=4,
            )
            db_session.add(task)
        db_session.commit()

        service = AnalyticsService(db_session)
        result = service.get_completion_rate(period="all")

        assert result["average"] == pytest.approx(70.0, abs=1)

    def test_category_distribution(self, db_session):
        """Test task distribution by category."""
        work_cat = Category(name="Work", color="#3B82F6")
        personal_cat = Category(name="Personal", color="#10B981")
        db_session.add(work_cat)
        db_session.add(personal_cat)
        db_session.commit()

        # Create 6 work tasks and 4 personal tasks
        for i in range(6):
            task = Task(title=f"Work Task {i}", category_id=work_cat.id, priority=4)
            db_session.add(task)
        for i in range(4):
            task = Task(title=f"Personal Task {i}", category_id=personal_cat.id, priority=2)
            db_session.add(task)
        db_session.commit()

        service = AnalyticsService(db_session)
        distribution = service.get_category_distribution(period="all")

        work_dist = next(d for d in distribution if d["name"] == "Work")
        assert work_dist["count"] == 6
        assert work_dist["percentage"] == pytest.approx(60.0, abs=1)

    def test_dashboard_overview(self, db_session):
        """Test dashboard overview statistics."""
        # Create various tasks
        for i in range(5):
            task = Task(title=f"Pending Task {i}", status="pending", priority=4)
            db_session.add(task)

        for i in range(3):
            task = Task(
                title=f"Completed Task {i}",
                status="completed",
                completed_at=datetime.now(timezone.utc),
                priority=4,
            )
            db_session.add(task)

        overdue_task = Task(
            title="Overdue Task",
            status="pending",
            due_date=datetime.now(timezone.utc) - timedelta(days=1),
            priority=4,
        )
        db_session.add(overdue_task)
        db_session.commit()

        service = AnalyticsService(db_session)
        overview = service.get_dashboard_overview()

        assert overview["total_tasks"] >= 9
        assert overview["pending_tasks"] >= 6
        assert overview["completed_today"] >= 3
        assert overview["overdue_tasks"] >= 1
import pytest
from datetime import datetime, timedelta, timezone
from app.services.analytics_service import AnalyticsService
from app.models.task import Task
from app.models.category import Category


class TestAnalyticsService:
    """Tests for AnalyticsService."""

    def test_completion_rate_calculation(self, db_session):
        """Test completion rate calculation."""
        # Create 10 tasks, 7 completed
        for i in range(10):
            task = Task(
                title=f"Task {i}",
                status="completed" if i < 7 else "pending",
                created_at=datetime.now(timezone.utc) - timedelta(days=i),
                completed_at=datetime.now(timezone.utc) if i < 7 else None,
                priority=4,
            )
            db_session.add(task)
        db_session.commit()

        service = AnalyticsService(db_session)
        result = service.get_completion_rate(period="all")

        assert result["average"] == pytest.approx(70.0, abs=1)

    def test_category_distribution(self, db_session):
        """Test task distribution by category."""
        work_cat = Category(name="Work", color="#3B82F6")
        personal_cat = Category(name="Personal", color="#10B981")
        db_session.add(work_cat)
        db_session.add(personal_cat)
        db_session.commit()

        # Create 6 work tasks and 4 personal tasks
        for i in range(6):
            task = Task(title=f"Work Task {i}", category_id=work_cat.id, priority=4)
            db_session.add(task)
        for i in range(4):
            task = Task(title=f"Personal Task {i}", category_id=personal_cat.id, priority=2)
            db_session.add(task)
        db_session.commit()

        service = AnalyticsService(db_session)
        distribution = service.get_category_distribution(period="all")

        work_dist = next(d for d in distribution if d["name"] == "Work")
        assert work_dist["count"] == 6
        assert work_dist["percentage"] == pytest.approx(60.0, abs=1)

    def test_heatmap_data_generation(self, db_session):
        """Test heatmap data for calendar visualization."""
        current_year = datetime.now(timezone.utc).year

        # Create completed tasks on specific dates
        for i in range(3):
            task = Task(
                title=f"Completed Task {i}",
                status="completed",
                completed_at=datetime(current_year, 5, 1, 10, 0),
                priority=4,
            )
            db_session.add(task)

        for i in range(5):
            task = Task(
                title=f"Completed Task {i+3}",
                status="completed",
                completed_at=datetime(current_year, 5, 2, 10, 0),
                priority=4,
            )
            db_session.add(task)
        db_session.commit()

        service = AnalyticsService(db_session)
        heatmap = service.get_heatmap_data(year=current_year)

        may_1 = next((h for h in heatmap if h["date"] == f"{current_year}-05-01"), None)
        assert may_1 is not None
        assert may_1["count"] == 3

    def test_dashboard_overview(self, db_session):
        """Test dashboard overview statistics."""
        # Create various tasks
        for i in range(5):
            task = Task(title=f"Pending Task {i}", status="pending", priority=4)
            db_session.add(task)

        for i in range(3):
            task = Task(
                title=f"Completed Task {i}",
                status="completed",
                completed_at=datetime.now(timezone.utc),
                priority=4,
            )
            db_session.add(task)

        overdue_task = Task(
            title="Overdue Task",
            status="pending",
            due_date=datetime.now(timezone.utc) - timedelta(days=1),
            priority=4,
        )
        db_session.add(overdue_task)
        db_session.commit()

        service = AnalyticsService(db_session)
        overview = service.get_dashboard_overview()

        assert overview["total_tasks"] >= 9
        assert overview["pending_tasks"] >= 6
        assert overview["completed_today"] >= 3
        assert overview["overdue_tasks"] >= 1

    def test_efficiency_trend(self, db_session):
        """Test efficiency trend calculation."""
        # Create tasks with estimated and actual times
        for i in range(5):
            task = Task(
                title=f"Efficient Task {i}",
                status="completed",
                estimated_minutes=60,
                actual_minutes=50,
                completed_at=datetime.now(timezone.utc) - timedelta(days=i),
                priority=4,
            )
            db_session.add(task)
        db_session.commit()

        service = AnalyticsService(db_session)
        trend = service.get_efficiency_trend(period="week")

        assert len(trend["data"]) > 0
import pytest
from datetime import datetime, timedelta, timezone
from app.services.analytics_service import AnalyticsService
from app.models.task import Task
from app.models.category import Category


class TestAnalyticsService:
    """Tests for AnalyticsService."""

    def test_completion_rate_calculation(self, db_session):
        """Test completion rate calculation."""
        for i in range(10):
            task = Task(
                title=f"Task {i}",
                status="completed" if i < 7 else "pending",
                created_at=datetime.now(timezone.utc) - timedelta(days=i),
                completed_at=datetime.now(timezone.utc) if i < 7 else None,
                priority=4,
            )
            db_session.add(task)
        db_session.commit()

        service = AnalyticsService(db_session)
        result = service.get_completion_rate(period="all")
        assert result["average"] == pytest.approx(70.0, abs=1)

    def test_category_distribution(self, db_session):
        """Test task distribution by category."""
        work_cat = Category(name="Work", color="#3B82F6")
        personal_cat = Category(name="Personal", color="#10B981")
        db_session.add(work_cat)
        db_session.add(personal_cat)
        db_session.commit()

        for i in range(6):
            task = Task(title=f"Work Task {i}", category_id=work_cat.id, priority=4)
            db_session.add(task)
        for i in range(4):
            task = Task(title=f"Personal Task {i}", category_id=personal_cat.id, priority=2)
            db_session.add(task)
        db_session.commit()

        service = AnalyticsService(db_session)
        distribution = service.get_category_distribution(period="all")

        work_dist = next(d for d in distribution if d["name"] == "Work")
        assert work_dist["count"] == 6
        assert work_dist["percentage"] == pytest.approx(60.0, abs=1)

    def test_dashboard_overview(self, db_session):
        """Test dashboard overview statistics."""
        for i in range(5):
            task = Task(title=f"Pending Task {i}", status="pending", priority=4)
            db_session.add(task)

        for i in range(3):
            task = Task(
                title=f"Completed Task {i}",
                status="completed",
                completed_at=datetime.now(timezone.utc),
                priority=4,
            )
            db_session.add(task)

        overdue_task = Task(
            title="Overdue Task",
            status="pending",
            due_date=datetime.now(timezone.utc) - timedelta(days=1),
            priority=4,
        )
        db_session.add(overdue_task)
        db_session.commit()

        service = AnalyticsService(db_session)
        overview = service.get_dashboard_overview()

        assert overview["total_tasks"] >= 9
        assert overview["pending_tasks"] >= 6
        assert overview["completed_today"] >= 3
        assert overview["overdue_tasks"] >= 1
