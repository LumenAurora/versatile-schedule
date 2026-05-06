from sqlalchemy import Column, Integer, String, Boolean, DateTime, JSON
from datetime import datetime
from app.database import Base


class SyncLog(Base):
    """Sync log model for tracking changes for synchronization."""

    __tablename__ = "sync_logs"

    id = Column(Integer, primary_key=True, index=True)
    operation_type = Column(String(20), nullable=False)  # create, update, delete
    entity_type = Column(String(20), nullable=False)  # task, category
    entity_id = Column(Integer, nullable=False)
    payload = Column(JSON, nullable=False)
    device_id = Column(String(100), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    synced = Column(Boolean, default=False)
    conflict_resolved = Column(Boolean, default=False)

    def to_dict(self):
        """Convert sync log to dictionary."""
        return {
            "id": self.id,
            "operation_type": self.operation_type,
            "entity_type": self.entity_type,
            "entity_id": self.entity_id,
            "payload": self.payload,
            "device_id": self.device_id,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "synced": self.synced,
        }
