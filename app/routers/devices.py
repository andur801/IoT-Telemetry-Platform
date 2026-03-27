from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app import models, schemas
from app.database import get_db
from datetime import datetime, timezone
from app.security.dependencies import get_current_user
import secrets

# 'Router' for device endpoints

router = APIRouter(prefix="/devices", tags=["Devices"])

DEVICE_ONLINE_THRESHOLD = 60  # How long before device will be offline in seconds

# --- Endpoints for POST ---

# POST endpoint - post device data
@router.post("", response_model=schemas.DeviceResponse)
def create_device(
    device: schemas.DeviceCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    device_data = device.model_dump()

    device_data["owner_id"] = current_user.id
    device_data["api_key"] = secrets.token_hex(16)

    db_device = models.Device(**device_data)

    db.add(db_device)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Invalid device data")

    db.refresh(db_device)

    device_dict = db_device.__dict__.copy()
    device_dict["status"] = "offline"

    return device_dict

# --- Endpoints for GET ---

# GET endpoint - get all devices for current user
@router.get("", response_model=list[schemas.DeviceResponse])
def list_devices(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    devices = db.query(models.Device).filter(
        models.Device.owner_id == current_user.id
    ).all()

    now = datetime.now(timezone.utc)

    for device in devices:
        last_seen = device.last_seen.replace(tzinfo=timezone.utc)
        delta = (now - last_seen).total_seconds()
        device.status = "online" if delta < DEVICE_ONLINE_THRESHOLD else "offline"

    return devices