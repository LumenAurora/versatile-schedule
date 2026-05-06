import pytest
from app.services.recurrence_service import RecurrenceService
from app.models.task import Task
from datetime import datetime, timedelta


class TestRecurrenceService:
    """Tests for RecurrenceService."""

    def test_parse_daily_rule(self):
        """Test parsing daily recurrence rule."""
        rule = "RRULE:FREQ=DAILY;INTERVAL=1"
        parsed = RecurrenceService.parse_recurrence_rule(rule)

        assert parsed["frequency"] == "daily"
        assert parsed["interval"] == 1

    def test_parse_weekly_rule(self):
        """Test parsing weekly recurrence with specific days."""
        rule = "RRULE:FREQ=WEEKLY;BYDAY=MO,WE,FR"
        parsed = RecurrenceService.parse_recurrence_rule(rule)

        assert parsed["frequency"] == "weekly"
        assert parsed["by_day"] == ["MO", "WE", "FR"]

    def test_parse_monthly_rule(self):
        """Test parsing monthly recurrence rule."""
        rule = "RRULE:FREQ=MONTHLY;BYMONTHDAY=1"
        parsed = RecurrenceService.parse_recurrence_rule(rule)

        assert parsed["frequency"] == "monthly"
        assert parsed["by_month_day"] == 1

    def test_parse_invalid_rule(self):
        """Test parsing invalid recurrence rule."""
        with pytest.raises(ValueError):
            RecurrenceService.parse_recurrence_rule("INVALID")

    def test_generate_next_instances(self, db_session):
        """Test generating next recurring task instances."""
        parent_task = Task(
            title="Daily Meeting",
            is_urgent=False,
            is_important=True,
            due_date=datetime.utcnow(),
            recurrence_rule="RRULE:FREQ=DAILY;INTERVAL=1",
            priority=2,
        )
        db_session.add(parent_task)
        db_session.commit()
        db_session.refresh(parent_task)

        service = RecurrenceService(db_session)
        instances = service.generate_next_instances(parent_task, count=5)

        assert len(instances) == 5
        for instance in instances:
            assert instance.is_recurring_instance == True
            assert instance.recurrence_parent_id == parent_task.id
            assert instance.status == "pending"

    def test_calculate_next_date_daily(self):
        """Test calculating next date for daily recurrence."""
        service = RecurrenceService(None)
        current = datetime(2026, 5, 6, 10, 0)
        next_date = service._calculate_next_date(current, "daily", 1, {})

        assert next_date == datetime(2026, 5, 7, 10, 0)

    def test_calculate_next_date_weekly(self):
        """Test calculating next date for weekly recurrence."""
        service = RecurrenceService(None)
        current = datetime(2026, 5, 6, 10, 0)
        next_date = service._calculate_next_date(current, "weekly", 1, {})

        assert next_date == datetime(2026, 5, 13, 10, 0)

    def test_calculate_next_date_monthly(self):
        """Test calculating next date for monthly recurrence."""
        service = RecurrenceService(None)
        current = datetime(2026, 5, 6, 10, 0)
        next_date = service._calculate_next_date(
            current, "monthly", 1, {"by_month_day": 6}
        )

        assert next_date.month == 6
        assert next_date.day == 6
