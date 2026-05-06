from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, Index
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Task(Base):
    """Task model for storing task information."""

    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    category_id = Column(Integer, ForeignKey("categories.id", ondelete="SET NULL"), nullable=True)

    # Eisenhower Matrix classification
    is_urgent = Column(Boolean, default=False)
    is_important = Column(Boolean, default=False)

    # Status tracking
    status = Column(String(20), default="pending")  # pending, in_progress, completed, cancelled

    # Time management
    due_date = Column(DateTime, nullable=True)
    start_date = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)

    # Recurring task support
    recurrence_rule = Column(String(200), nullable=True)
    recurrence_parent_id = Column(Integer, ForeignKey("tasks.id"), nullable=True)
    is_recurring_instance = Column(Boolean, default=False)

    # Priority (computed from urgent/important)
    priority = Column(Integer, default=1)

    # Metadata
    tags = Column(String(500), nullable=True)
    estimated_minutes = Column(Integer, nullable=True)
    actual_minutes = Column(Integer, nullable=True)

    # Sync fields
    version = Column(Integer, default=1)
    last_modified_by = Column(String(100), nullable=True)
    deleted_at = Column(DateTime, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    category = relationship("Category", back_populates="tasks")
    parent_task = relationship("Task", remote_side=[id], backref="child_tasks")

    # Indexes
    __table_args__ = (
        Index('idx_tasks_status', 'status'),
        Index('idx_tasks_due_date', 'due_date'),
        Index('idx_tasks_eisenhower', 'is_urgent', 'is_important'),
        Index('idx_tasks_deleted', 'deleted_at'),
    )

    def calculate_priority(self):
        """Calculate priority based on urgent and important flags."""
        if self.is_urgent and self.is_important:
            return 4  # Q1: Do First
        elif self.is_urgent and not self.is_important:
            return 3  # Q3: Delegate
        elif not self.is_urgent and self.is_important:
            return 2  # Q2: Schedule
        else:
            return 1  # Q4: Eliminate

    def to_dict(self):
        """Convert task to dictionary."""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "category_id": self.category_id,
            "is_urgent": self.is_urgent,
            "is_important": self.is_important,
            "status": self.status,
            "due_date": self.due_date.isoformat() if self.due_date else None,
            "start_date": self.start_date.isoformat() if self.start_date else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "recurrence_rule": self.recurrence_rule,
            "recurrence_parent_id": self.recurrence_parent_id,
            "is_recurring_instance": self.is_recurring_instance,
            "priority": self.priority,
            "tags": self.tags,
            "estimated_minutes": self.estimated_minutes,
            "actual_minutes": self.actual_minutes,
            "version": self.version,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
