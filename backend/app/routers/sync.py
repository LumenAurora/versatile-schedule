from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.sync_service import SyncService
from app.schemas.sync import (
    SyncPushRequest,
    SyncChangesResponse,
    ExportDataResponse,
    ImportDataRequest,
    ImportDataResponse,
)

router = APIRouter(prefix="/api/v1/sync", tags=["sync"])


@router.get("/changes")
def get_sync_changes(
    device_id: str = Query(..., description="Device ID"),
    db: Session = Depends(get_db),
):
    """Get unsynced changes for a device."""
    service = SyncService(db)
    changes = service.get_unsynced_changes(device_id)
    return {
        "changes": [change.to_dict() for change in changes],
        "count": len(changes),
    }


@router.post("/push")
def push_changes(request: SyncPushRequest, db: Session = Depends(get_db)):
    """Push local changes to server."""
    service = SyncService(db)

    accepted = 0
    for change in request.changes:
        try:
            service.log_change(
                operation_type=change["operation_type"],
                entity_type=change["entity_type"],
                entity_id=change["entity_id"],
                payload=change["payload"],
                device_id=request.device_id,
            )
            accepted += 1
        except Exception as e:
            pass  # Log error but continue

    return {"accepted": accepted, "message": f"Successfully synced {accepted} changes"}


@router.post("/export")
def export_data(db: Session = Depends(get_db)):
    """Export all data for file sync."""
    service = SyncService(db)
    return service.export_data()


@router.post("/import")
def import_data(request: ImportDataRequest, db: Session = Depends(get_db)):
    """Import data from file sync."""
    service = SyncService(db)
    result = service.import_data(request.import_data, request.checksum)
    return result


@router.get("/status")
def get_sync_status(
    device_id: str = Query(..., description="Device ID"),
    db: Session = Depends(get_db),
):
    """Get sync status for a device."""
    service = SyncService(db)
    changes = service.get_unsynced_changes(device_id)
    return {
        "device_id": device_id,
        "pending_changes": len(changes),
        "last_sync": None,  # TODO: Track last sync time per device
    }
