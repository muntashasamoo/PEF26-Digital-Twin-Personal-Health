"""
Wearables Integration & Sync API Routes.
Satisfies:
- FR-03: Connect and disconnect wearable account through Wearables API.
- US-03: Status tracking, token storage, disconnection isolation.
- FR-04: Automatic 60-min sync and manual "Sync Now" ingestion with retry logic (NFR-08).
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from app.auth.service import get_current_user
from app.database.db import get_connection
from app.wearables.connector import (
    SUPPORTED_PROVIDERS, connect_wearable_account,
    disconnect_wearable_account, sync_wearable_data
)

router = APIRouter(prefix="/wearables", tags=["Wearables Integration"])

class ConnectWearableRequest(BaseModel):
    provider: str
    device_name: Optional[str] = None

class SyncRequest(BaseModel):
    days_to_sync: Optional[int] = 1
    simulate_failure: Optional[bool] = False

@router.get("/status")
def get_wearable_status(current_user: dict = Depends(get_current_user)):
    """Returns the current wearable connection and sync telemetry (US-03)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT provider, device_name, is_connected, last_sync_time, sync_status, failed_attempts
    FROM wearable_connections
    WHERE user_id = ?
    """, (current_user["id"],))
    row = cursor.fetchone()
    conn.close()

    if not row or not row["is_connected"]:
        return {
            "is_connected": False,
            "status": "Not connected",
            "provider": None,
            "device_name": None,
            "last_sync_time": None,
            "supported_providers": SUPPORTED_PROVIDERS
        }

    return {
        "is_connected": True,
        "status": "Connected",
        "provider": row["provider"],
        "device_name": row["device_name"],
        "last_sync_time": row["last_sync_time"],
        "sync_status": row["sync_status"],
        "supported_providers": SUPPORTED_PROVIDERS
    }

@router.post("/connect")
def connect_wearable(req: ConnectWearableRequest, current_user: dict = Depends(get_current_user)):
    """Connects a wearable device/API account (FR-03, US-03)."""
    res = connect_wearable_account(current_user["id"], req.provider, req.device_name)
    if not res.get("success"):
        raise HTTPException(status_code=400, detail=res.get("error"))
    return res

@router.post("/disconnect")
def disconnect_wearable(current_user: dict = Depends(get_current_user)):
    """Disconnects wearable device and revokes tokens (FR-03, US-03)."""
    return disconnect_wearable_account(current_user["id"])

@router.post("/sync")
def trigger_manual_sync(req: SyncRequest, current_user: dict = Depends(get_current_user)):
    """Triggers on-demand 'Sync Now' ingestion with 3-retry resilience (FR-04, US-04, NFR-08)."""
    res = sync_wearable_data(
        current_user["id"],
        days_to_sync=req.days_to_sync or 1,
        simulate_failure=req.simulate_failure or False
    )
    if not res.get("success"):
        raise HTTPException(status_code=502, detail=res.get("error"))
    return res
