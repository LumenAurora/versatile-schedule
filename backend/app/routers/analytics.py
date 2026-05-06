from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.analytics_service import AnalyticsService

router = APIRouter(prefix="/api/v1/analytics", tags=["analytics"])


@router.get("/completion-rate")
def get_completion_rate(
    period: str = Query("month", description="Time period (week/month/year/all)"),
    db: Session = Depends(get_db),
):
    """Get task completion rate over time."""
    service = AnalyticsService(db)
    return service.get_completion_rate(period)


@router.get("/category-distribution")
def get_category_distribution(
    period: str = Query("month", description="Time period (week/month/year/all)"),
    db: Session = Depends(get_db),
):
    """Get task distribution by category."""
    service = AnalyticsService(db)
    return service.get_category_distribution(period)


@router.get("/efficiency-trend")
def get_efficiency_trend(
    period: str = Query("month", description="Time period (week/month/year/all)"),
    db: Session = Depends(get_db),
):
    """Get efficiency trend analysis."""
    service = AnalyticsService(db)
    return service.get_efficiency_trend(period)


@router.get("/heatmap")
def get_heatmap(
    year: int = Query(None, description="Year (defaults to current year)"),
    db: Session = Depends(get_db),
):
    """Get task completion heatmap data."""
    service = AnalyticsService(db)
    return service.get_heatmap_data(year)


@router.get("/summary")
def get_analytics_summary(
    period: str = Query("month", description="Time period (week/month/year/all)"),
    db: Session = Depends(get_db),
):
    """Get overall analytics summary."""
    service = AnalyticsService(db)

    completion_rate = service.get_completion_rate(period)
    category_dist = service.get_category_distribution(period)
    efficiency = service.get_efficiency_trend(period)

    return {
        "period": period,
        "completion_rate": completion_rate["average"],
        "category_distribution": category_dist,
        "efficiency_trend": efficiency,
    }
