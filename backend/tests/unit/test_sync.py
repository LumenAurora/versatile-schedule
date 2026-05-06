import pytest
from app.services.sync_service import SyncService
from app.models.task import Task
from app.models.category import Category


class TestSyncService:
    """Tests for SyncService."""

    def test_log_change(self, db_session):
        """Test logging a change for sync."""
        service = SyncService(db_session)
        log = service.log_change(
            operation_type="create",
            entity_type="task",
            entity_id=1,
            payload={"title": "Test Task"},
            device_id="device-001",
        )

        assert log.operation_type == "create"
        assert log.entity_type == "task"
        assert log.entity_id == 1
        assert log.synced == False

    def test_get_unsynced_changes(self, db_session):
        """Test getting unsynced changes."""
        service = SyncService(db_session)

        # Create some changes
        service.log_change("create", "task", 1, {"title": "Task 1"}, "device-001")
        service.log_change("update", "task", 1, {"title": "Updated"}, "device-002")

        # Get changes for device-001 (should only see device-002's changes)
        changes = service.get_unsynced_changes("device-001")
        assert len(changes) == 1
        assert changes[0].device_id == "device-002"

    def test_mark_as_synced(self, db_session):
        """Test marking changes as synced."""
        service = SyncService(db_session)
        log = service.log_change("create", "task", 1, {}, "device-001")

        service.mark_as_synced([log.id])

        updated = db_session.query(type(log)).filter(type(log).id == log.id).first()
        assert updated.synced == True

    def test_export_data(self, db_session):
        """Test exporting data."""
        # Create test data
        category = Category(name="Work", color="#3B82F6")
        db_session.add(category)
        db_session.commit()

        task = Task(
            title="Export Test",
            category_id=category.id,
            is_urgent=True,
            is_important=True,
            priority=4,
            status="pending",
        )
        db_session.add(task)
        db_session.commit()

        service = SyncService(db_session)
        export = service.export_data()

        assert "version" in export
        assert "checksum" in export
        assert "data" in export
        assert len(export["data"]["tasks"]) >= 1
        assert len(export["data"]["categories"]) >= 1
import pytest
from app.services.sync_service import SyncService
from app.models.task import Task
from app.models.category import Category


class TestSyncService:
    """Tests for SyncService."""

    def test_log_change(self, db_session):
        """Test logging a change for sync."""
        service = SyncService(db_session)
        log = service.log_change(
            operation_type="create",
            entity_type="task",
            entity_id=1,
            payload={"title": "Test Task"},
            device_id="device-001",
        )

        assert log.operation_type == "create"
        assert log.entity_type == "task"
        assert log.entity_id == 1
        assert log.synced == False

    def test_get_unsynced_changes(self, db_session):
        """Test getting unsynced changes."""
        service = SyncService(db_session)

        # Create some changes
        service.log_change("create", "task", 1, {"title": "Task 1"}, "device-001")
        service.log_change("update", "task", 1, {"title": "Updated"}, "device-002")

        # Get changes for device-001 (should only see device-002's changes)
        changes = service.get_unsynced_changes("device-001")
        assert len(changes) == 1
        assert changes[0].device_id == "device-002"

    def test_mark_as_synced(self, db_session):
        """Test marking changes as synced."""
        service = SyncService(db_session)
        log = service.log_change("create", "task", 1, {}, "device-001")

        service.mark_as_synced([log.id])

        assert log.synced == True

    def test_export_data(self, db_session):
        """Test exporting data."""
        # Create test data
        category = Category(name="Work", color="#3B82F6")
        db_session.add(category)
        db_session.commit()

        task = Task(
            title="Export Test",
            category_id=category.id,
            is_urgent=True,
            is_important=True,
            priority=4,
            status="pending",
        )
        db_session.add(task)
        db_session.commit()

        service = SyncService(db_session)
        export = service.export_data()

        assert "version" in export
        assert "checksum" in export
        assert "data" in export
        assert len(export["data"]["tasks"]) >= 1
        assert len(export["data"]["categories"]) >= 1

    def test_import_data_valid_checksum(self, db_session):
        """Test importing data with valid checksum."""
        import_data = {
            "tasks": [],
            "categories": [{"id": 100, "name": "Imported", "color": "#FF0000", "icon": None, "sort_order": 0, "is_active": True}],
        }

        import json
        import hashlib
        data_str = json.dumps(import_data, sort_keys=True)
        checksum = hashlib.sha256(data_str.encode()).hexdigest()

        service = SyncService(db_session)
        result = service.import_data(import_data, checksum)

        assert result["imported"] == 1
        assert len(result["conflicts"]) == 0

    def test_import_data_invalid_checksum(self, db_session):
        """Test importing data with invalid checksum raises error."""
        import_data = {"tasks": [], "categories": []}

        service = SyncService(db_session)
        with pytest.raises(ValueError, match="Data integrity check failed"):
            service.import_data(import_data, "invalid_checksum")
import pytest
from app.services.sync_service import SyncService
from app.models.task import Task
from app.models.category import Category


class TestSyncService:
    """Tests for SyncService."""

    def test_log_change(self, db_session):
        """Test logging a change for sync."""
        service = SyncService(db_session)
        log = service.log_change(
            operation_type="create",
            entity_type="task",
            entity_id=1,
            payload={"title": "Test Task"},
            device_id="device-001",
        )
        assert log.operation_type == "create"
        assert log.entity_type == "task"
        assert log.entity_id == 1
        assert log.synced == False

    def test_export_data(self, db_session):
        """Test exporting data."""
        category = Category(name="Work", color="#3B82F6")
        db_session.add(category)
        db_session.commit()

        task = Task(
            title="Export Test",
            category_id=category.id,
            is_urgent=True,
            is_important=True,
            priority=4,
            status="pending",
        )
        db_session.add(task)
        db_session.commit()

        service = SyncService(db_session)
        export = service.export_data()

        assert "version" in export
        assert "checksum" in export
        assert "data" in export
        assert len(export["data"]["tasks"]) >= 1
