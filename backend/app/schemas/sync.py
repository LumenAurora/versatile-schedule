from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class SyncLogResponse(BaseModel):
    """Schema for sync log response."""
    id: int
    operation_type: str
    entity_type: str
    entity_id: int
    payload: Dict[str, Any]
    device_id: str
    timestamp: datetime
    synced: bool

    class Config:
        from_attributes = True


class SyncPushRequest(BaseModel):
    """Schema for pushing sync changes."""
    device_id: str
    changes: List[Dict[str, Any]]


class SyncChangesResponse(BaseModel):
    """Schema for sync changes response."""
    changes: List[SyncLogResponse]
    timestamp: datetime


class ExportDataResponse(BaseModel):
    """Schema for data export response."""
    version: str = "1.0"
    exported_at: datetime
    checksum: str
    data: Dict[str, Any]


class ImportDataRequest(BaseModel):
    """Schema for data import request."""
    import_data: Dict[str, Any]
    checksum: str


class ImportDataResponse(BaseModel):
    """Schema for data import response."""
    imported: int
    conflicts: List[Dict[str, Any]]
