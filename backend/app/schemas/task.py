from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class TaskBase(BaseModel):
    """Base schema for task."""
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    category_id: Optional[int] = None
    is_urgent: bool = False
    is_important: bool = False
    due_date: Optional[datetime] = None
    start_date: Optional[datetime] = None
    recurrence_rule: Optional[str] = None
    tags: Optional[str] = None
    estimated_minutes: Optional[int] = None


class CreateTask(TaskBase):
    """Schema for creating a task."""
    pass


class UpdateTask(BaseModel):
    """Schema for updating a task."""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    category_id: Optional[int] = None
    is_urgent: Optional[bool] = None
    is_important: Optional[bool] = None
    status: Optional[str] = None
    due_date: Optional[datetime] = None
    start_date: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    recurrence_rule: Optional[str] = None
    tags: Optional[str] = None
    estimated_minutes: Optional[int] = None
    actual_minutes: Optional[int] = None


class TaskResponse(TaskBase):
    """Schema for task response."""
    id: int
    status: str = "pending"
    completed_at: Optional[datetime] = None
    recurrence_parent_id: Optional[int] = None
    is_recurring_instance: bool = False
    priority: int = 1
    actual_minutes: Optional[int] = None
    version: int = 1
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TaskListResponse(BaseModel):
    """Schema for task list response."""
    tasks: List[TaskResponse]
    total: int
    page: int = 1
    limit: int = 50
