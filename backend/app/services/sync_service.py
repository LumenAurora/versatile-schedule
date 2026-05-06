import hashlib
import json
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from app.models.sync_log import SyncLog
from app.models.task import Task
from app.models.category import Category
from app.utils.logger import logger


class SyncService:
    """Service for data synchronization."""

    def __init__(self, db: Session):
        self.db = db

    def log_change(
        self,
        operation_type: str,
        entity_type: str,
        entity_id: int,
        payload: Dict[str, Any],
        device_id: str,
    ) -> SyncLog:
        """Log a change for synchronization."""
        try:
            sync_log = SyncLog(
                operation_type=operation_type,
                entity_type=entity_type,
                entity_id=entity_id,
                payload=payload,
                device_id=device_id,
                timestamp=datetime.now(timezone.utc),
                synced=False,
            )
            self.db.add(sync_log)
            self.db.commit()
            self.db.refresh(sync_log)
            logger.info(f"Sync change logged: {operation_type} {entity_type}:{entity_id}")
            return sync_log
        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to log sync change: {e}")
            raise

    def get_unsynced_changes(self, device_id: str) -> List[SyncLog]:
        """Get unsynced changes for a device."""
        try:
            changes = (
                self.db.query(SyncLog)
                .filter(
                    SyncLog.synced == False,
                    SyncLog.device_id != device_id,
                )
                .order_by(SyncLog.timestamp.asc())
                .all()
            )
            return changes
        except Exception as e:
            logger.error(f"Failed to get unsynced changes: {e}")
            raise

    def mark_as_synced(self, log_ids: List[int]) -> bool:
        """Mark sync logs as synced."""
        try:
            self.db.query(SyncLog).filter(SyncLog.id.in_(log_ids)).update(
                {"synced": True}, synchronize_session=False
            )
            self.db.commit()
            return True
        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to mark as synced: {e}")
            raise

    def export_data(self) -> Dict[str, Any]:
        """Export all data for file sync."""
        try:
            tasks = self.db.query(Task).filter(Task.deleted_at.is_(None)).all()
            categories = self.db.query(Category).filter(Category.is_active == True).all()

            export_data = {
                "tasks": [self._task_to_dict(t) for t in tasks],
                "categories": [self._category_to_dict(c) for c in categories],
            }

            # Calculate checksum
            data_str = json.dumps(export_data, sort_keys=True)
            checksum = hashlib.sha256(data_str.encode()).hexdigest()

            return {
                "version": "1.0",
                "exported_at": datetime.now(timezone.utc).isoformat(),
                "checksum": checksum,
                "data": export_data,
            }
        except Exception as e:
            logger.error(f"Failed to export data: {e}")
            raise

    def import_data(
        self, import_data: Dict[str, Any], checksum: str
    ) -> Dict[str, Any]:
        """Import data from file sync."""
        try:
            # Verify checksum
            data_str = json.dumps(import_data, sort_keys=True)
            calculated_checksum = hashlib.sha256(data_str.encode()).hexdigest()

            if calculated_checksum != checksum:
                raise ValueError("Data integrity check failed")

            imported_count = 0
            conflicts = []

            # Import categories
            for cat_data in import_data.get("categories", []):
                existing = (
                    self.db.query(Category).filter(Category.id == cat_data["id"]).first()
                )
                if existing:
                    # Check for conflicts
                    if existing.name != cat_data["name"]:
                        conflicts.append(
                            {
                                "type": "category",
                                "id": cat_data["id"],
                                "local": existing.name,
                                "remote": cat_data["name"],
                            }
                        )
                    continue

                category = Category(**cat_data)
                self.db.add(category)
                imported_count += 1

            # Import tasks
            for task_data in import_data.get("tasks", []):
                existing = (
                    self.db.query(Task).filter(Task.id == task_data["id"]).first()
                )
                if existing:
                    # Check for conflicts
                    if existing.title != task_data["title"]:
                        conflicts.append(
                            {
                                "type": "task",
                                "id": task_data["id"],
                                "local": existing.title,
                                "remote": task_data["title"],
                            }
                        )
                    continue

                task = Task(**task_data)
                self.db.add(task)
                imported_count += 1

            self.db.commit()
            logger.info(f"Imported {imported_count} items with {len(conflicts)} conflicts")

            return {"imported": imported_count, "conflicts": conflicts}

        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to import data: {e}")
            raise

    def _task_to_dict(self, task: Task) -> Dict[str, Any]:
        """Convert task to dictionary for export."""
        return {
            "id": task.id,
            "title": task.title,
            "description": task.description,
            "category_id": task.category_id,
            "is_urgent": task.is_urgent,
            "is_important": task.is_important,
            "status": task.status,
            "due_date": task.due_date.isoformat() if task.due_date else None,
            "start_date": task.start_date.isoformat() if task.start_date else None,
            "completed_at": task.completed_at.isoformat() if task.completed_at else None,
            "recurrence_rule": task.recurrence_rule,
            "recurrence_parent_id": task.recurrence_parent_id,
            "is_recurring_instance": task.is_recurring_instance,
            "priority": task.priority,
            "tags": task.tags,
            "estimated_minutes": task.estimated_minutes,
            "actual_minutes": task.actual_minutes,
            "version": task.version,
        }

    def _category_to_dict(self, category: Category) -> Dict[str, Any]:
        """Convert category to dictionary for export."""
        return {
            "id": category.id,
            "name": category.name,
            "color": category.color,
            "icon": category.icon,
            "sort_order": category.sort_order,
            "is_active": category.is_active,
        }
