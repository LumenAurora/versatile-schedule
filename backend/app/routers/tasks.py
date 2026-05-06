from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime

from app.database import get_db
from app.services.task_service import TaskService
from app.schemas.task import (
    CreateTask,
    UpdateTask,
    TaskResponse,
    TaskListResponse,
)

router = APIRouter(prefix="/api/v1/tasks", tags=["tasks"])


@router.get("/", response_model=TaskListResponse)
def list_tasks(
    status: Optional[str] = Query(None, description="Filter by status"),
    category_id: Optional[int] = Query(None, description="Filter by category"),
    is_urgent: Optional[bool] = Query(None, description="Filter by urgent"),
    is_important: Optional[bool] = Query(None, description="Filter by important"),
    due_date_from: Optional[datetime] = Query(None, description="Due date from"),
    due_date_to: Optional[datetime] = Query(None, description="Due date to"),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(50, ge=1, le=200, description="Items per page"),
    db: Session = Depends(get_db),
):
    """List all tasks with optional filters."""
    service = TaskService(db)
    tasks, total = service.get_tasks(
        status=status,
        category_id=category_id,
        is_urgent=is_urgent,
        is_important=is_important,
        due_date_from=due_date_from,
        due_date_to=due_date_to,
        page=page,
        limit=limit,
    )

    return TaskListResponse(
        tasks=[TaskResponse.model_validate(task) for task in tasks],
        total=total,
        page=page,
        limit=limit,
    )


@router.get("/{task_id}", response_model=TaskResponse)
def get_task(task_id: int, db: Session = Depends(get_db)):
    """Get a single task by ID."""
    service = TaskService(db)
    task = service.get_task_by_id(task_id)

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    return TaskResponse.model_validate(task)


@router.post("/", response_model=TaskResponse)
def create_task(task_data: CreateTask, db: Session = Depends(get_db)):
    """Create a new task."""
    service = TaskService(db)
    task = service.create_task(task_data.model_dump())
    return TaskResponse.model_validate(task)


@router.put("/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: int, task_data: UpdateTask, db: Session = Depends(get_db)
):
    """Update a task."""
    service = TaskService(db)
    task = service.update_task(task_id, task_data.model_dump(exclude_unset=True))

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    return TaskResponse.model_validate(task)


@router.delete("/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db)):
    """Delete a task (soft delete)."""
    service = TaskService(db)
    success = service.delete_task(task_id)

    if not success:
        raise HTTPException(status_code=404, detail="Task not found")

    return {"message": "Task deleted successfully"}


@router.post("/{task_id}/complete", response_model=TaskResponse)
def complete_task(task_id: int, db: Session = Depends(get_db)):
    """Mark a task as completed."""
    service = TaskService(db)
    task = service.complete_task(task_id)

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    return TaskResponse.model_validate(task)


@router.post("/{task_id}/uncomplete", response_model=TaskResponse)
def uncomplete_task(task_id: int, db: Session = Depends(get_db)):
    """Undo task completion - move back to pending status."""
    service = TaskService(db)
    task = service.uncomplete_task(task_id)

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    return TaskResponse.model_validate(task)
