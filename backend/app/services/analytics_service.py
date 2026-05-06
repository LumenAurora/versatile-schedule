from datetime import datetime, timedelta
from typing import List, Dict
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.task import Task
from app.models.category import Category
from app.utils.logger import logger


class AnalyticsService:
    """Service for analytics and statistics."""

    def __init__(self, db: Session):
        self.db = db

    def get_completion_rate(self, period: str = "month") -> Dict:
        """
        Calculate task completion rate over time period.

        Args:
            period: Time period ('week', 'month', 'year', 'all')

        Returns:
            Dictionary with average rate and daily breakdown
        """
        try:
            start_date = self._get_period_start(period)

            query = self.db.query(Task).filter(
                Task.created_at >= start_date, Task.deleted_at.is_(None)
            )

            total_tasks = query.count()
            completed_tasks = query.filter(Task.status == "completed").count()

            rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0

            # Daily breakdown for chart
            daily_data = []
            current_date = start_date
            end_date = datetime.utcnow()

            while current_date <= end_date:
                next_date = current_date + timedelta(days=1)

                day_total = (
                    self.db.query(Task)
                    .filter(
                        Task.created_at >= current_date,
                        Task.created_at < next_date,
                        Task.deleted_at.is_(None),
                    )
                    .count()
                )

                day_completed = (
                    self.db.query(Task)
                    .filter(
                        Task.created_at >= current_date,
                        Task.created_at < next_date,
                        Task.status == "completed",
                        Task.deleted_at.is_(None),
                    )
                    .count()
                )

                daily_rate = (
                    (day_completed / day_total * 100) if day_total > 0 else 0
                )

                daily_data.append(
                    {
                        "date": current_date.strftime("%Y-%m-%d"),
                        "rate": round(daily_rate, 2),
                        "total": day_total,
                        "completed": day_completed,
                    }
                )

                current_date = next_date

            return {"average": round(rate, 2), "data": daily_data}

        except Exception as e:
            logger.error(f"Failed to calculate completion rate: {e}")
            raise

    def get_category_distribution(self, period: str = "month") -> List[Dict]:
        """
        Get task distribution by category.

        Args:
            period: Time period ('week', 'month', 'year', 'all')

        Returns:
            List of dictionaries with category stats
        """
        try:
            start_date = self._get_period_start(period)

            categories = self.db.query(Category).filter(Category.is_active == True).all()
            distribution = []

            for category in categories:
                count = (
                    self.db.query(Task)
                    .filter(
                        Task.category_id == category.id,
                        Task.created_at >= start_date,
                        Task.deleted_at.is_(None),
                    )
                    .count()
                )

                distribution.append(
                    {
                        "id": category.id,
                        "name": category.name,
                        "color": category.color,
                        "count": count,
                    }
                )

            total = sum(d["count"] for d in distribution)
            for d in distribution:
                d["percentage"] = (
                    round((d["count"] / total * 100), 2) if total > 0 else 0
                )

            return distribution

        except Exception as e:
            logger.error(f"Failed to calculate category distribution: {e}")
            raise

    def get_efficiency_trend(self, period: str = "month") -> Dict:
        """
        Analyze efficiency: estimated vs actual time.

        Args:
            period: Time period ('week', 'month', 'year', 'all')

        Returns:
            Dictionary with efficiency data
        """
        try:
            start_date = self._get_period_start(period)

            tasks_with_time = (
                self.db.query(Task)
                .filter(
                    Task.estimated_minutes.isnot(None),
                    Task.actual_minutes.isnot(None),
                    Task.status == "completed",
                    Task.completed_at >= start_date,
                    Task.deleted_at.is_(None),
                )
                .all()
            )

            daily_data = {}
            for task in tasks_with_time:
                date_key = task.completed_at.strftime("%Y-%m-%d")
                if date_key not in daily_data:
                    daily_data[date_key] = {"estimated": 0, "actual": 0}
                daily_data[date_key]["estimated"] += task.estimated_minutes
                daily_data[date_key]["actual"] += task.actual_minutes

            data = []
            for date, values in sorted(daily_data.items()):
                efficiency = (
                    round((values["estimated"] / values["actual"] * 100), 2)
                    if values["actual"] > 0
                    else 0
                )
                data.append(
                    {
                        "date": date,
                        "estimated": values["estimated"],
                        "actual": values["actual"],
                        "efficiency": efficiency,
                    }
                )

            return {"data": data}

        except Exception as e:
            logger.error(f"Failed to calculate efficiency trend: {e}")
            raise

    def get_heatmap_data(self, year: int = None) -> List[Dict]:
        """
        Get task completion data for heatmap calendar.

        Args:
            year: Year to get data for (defaults to current year)

        Returns:
            List of dictionaries with date and completion count
        """
        try:
            if year is None:
                year = datetime.utcnow().year

            start_date = datetime(year, 1, 1)
            end_date = datetime(year + 1, 1, 1)

            completions = (
                self.db.query(
                    func.date(Task.completed_at).label("date"),
                    func.count(Task.id).label("count"),
                )
                .filter(
                    Task.status == "completed",
                    Task.completed_at >= start_date,
                    Task.completed_at < end_date,
                    Task.deleted_at.is_(None),
                )
                .group_by(func.date(Task.completed_at))
                .all()
            )

            return [
                {"date": row.date, "count": row.count} for row in completions
            ]

        except Exception as e:
            logger.error(f"Failed to get heatmap data: {e}")
            raise

    def get_dashboard_overview(self) -> Dict:
        """
        Get dashboard overview statistics.

        Returns:
            Dictionary with summary statistics
        """
        try:
            total_tasks = (
                self.db.query(Task)
                .filter(Task.deleted_at.is_(None))
                .count()
            )

            pending_tasks = (
                self.db.query(Task)
                .filter(Task.status == "pending", Task.deleted_at.is_(None))
                .count()
            )

            completed_today = (
                self.db.query(Task)
                .filter(
                    Task.status == "completed",
                    Task.completed_at >= datetime.utcnow().replace(
                        hour=0, minute=0, second=0, microsecond=0
                    ),
                    Task.deleted_at.is_(None),
                )
                .count()
            )

            overdue_tasks = (
                self.db.query(Task)
                .filter(
                    Task.status == "pending",
                    Task.due_date < datetime.utcnow(),
                    Task.deleted_at.is_(None),
                )
                .count()
            )

            # Quadrant distribution
            q1_count = (
                self.db.query(Task)
                .filter(
                    Task.is_urgent == True,
                    Task.is_important == True,
                    Task.deleted_at.is_(None),
                )
                .count()
            )
            q2_count = (
                self.db.query(Task)
                .filter(
                    Task.is_urgent == False,
                    Task.is_important == True,
                    Task.deleted_at.is_(None),
                )
                .count()
            )
            q3_count = (
                self.db.query(Task)
                .filter(
                    Task.is_urgent == True,
                    Task.is_important == False,
                    Task.deleted_at.is_(None),
                )
                .count()
            )
            q4_count = (
                self.db.query(Task)
                .filter(
                    Task.is_urgent == False,
                    Task.is_important == False,
                    Task.deleted_at.is_(None),
                )
                .count()
            )

            return {
                "total_tasks": total_tasks,
                "pending_tasks": pending_tasks,
                "completed_today": completed_today,
                "overdue_tasks": overdue_tasks,
                "quadrant_distribution": {
                    "q1": q1_count,
                    "q2": q2_count,
                    "q3": q3_count,
                    "q4": q4_count,
                },
            }

        except Exception as e:
            logger.error(f"Failed to get dashboard overview: {e}")
            raise

    def _get_period_start(self, period: str) -> datetime:
        """Get start date for a given period."""
        now = datetime.utcnow()

        if period == "week":
            return now - timedelta(days=7)
        elif period == "month":
            return now - timedelta(days=30)
        elif period == "year":
            return now - timedelta(days=365)
        else:
            return datetime(2000, 1, 1)  # Far past for 'all'
