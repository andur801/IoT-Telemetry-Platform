from fastapi import APIRouter, Depends, HTTPException, Header
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from sqlalchemy import func
from app import models, schemas
from app.database import get_db
from app.security.dependencies import get_current_user
from datetime import datetime, timezone, timedelta
from collections import defaultdict


router = APIRouter(tags=["Telemetry"])

MAX_RECORDS_PER_DEVICE = 1000 # Max telemetry records to keep per device (oldest records will be deleted when limit is exceeded)
security = HTTPBearer()

# --- Endpoints for GET ---

# GET device/id/telemetry - Get telemetry records
@router.get("/devices/{device_id}/telemetry", response_model=list[schemas.TelemetryResponse])
def get_device_telemetry(
    device_id: int,
    minutes: int | None = None,
    limit: int = 50,
    offset: int = 0,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    device = db.query(models.Device).filter(
        models.Device.id == device_id,
        models.Device.owner_id == current_user.id
    ).first()

    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    query = db.query(models.TelemetryRecord).filter(
        models.TelemetryRecord.device_id == device_id
    )

    if minutes is not None:
        cutoff = datetime.utcnow() - timedelta(minutes=minutes)

        query = query.filter(
            models.TelemetryRecord.timestamp >= cutoff
        )

    records = (
        query
        .order_by(models.TelemetryRecord.timestamp.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    return records


# --- Endpoints for POST ---

# POST /devices/id/telemetry - Create telemetry record
@router.post("/devices/{device_id}/telemetry", response_model=schemas.TelemetryResponse)
def create_telemetry(
    device_id: int,
    record: schemas.TelemetryCreate,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    api_key = credentials.credentials
    # print(f"\033[92mINFO\033[0m:\t {api_key}")
    print(f"{'\033[92m'}INFO{'\033[0m'}:\tTelemetry received | device={device_id} | metric={record.metric_type} | value={record.value}")

    device = db.query(models.Device).filter(models.Device.id == device_id).first()

    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    if device.api_key != api_key:
        raise HTTPException(status_code=403, detail="Invalid API key")

    device.last_seen = datetime.now(timezone.utc)

    telemetry = models.TelemetryRecord(
        device_id=device_id,
        metric_type=record.metric_type,
        value=record.value
    )

    db.add(telemetry)
    db.commit()
    db.refresh(telemetry)

    count = db.query(models.TelemetryRecord).filter(
        models.TelemetryRecord.device_id == device_id
    ).count()

    if count > MAX_RECORDS_PER_DEVICE:

        oldest_records = (
            db.query(models.TelemetryRecord)
            .filter(models.TelemetryRecord.device_id == device_id)
            .order_by(models.TelemetryRecord.timestamp.asc())
            .limit(count - MAX_RECORDS_PER_DEVICE)
            .all()
        )

        for r in oldest_records:
            db.delete(r)

    db.commit()

    return telemetry


# --- Endpoints for Dashboard ---

# GET /devices/{device_id}/stats/grouped - Get stats by metric type
@router.get("/devices/{device_id}/stats/grouped", response_model=list[schemas.MetricStats])
def get_grouped_stats(
    device_id: int,
    minutes: int | None = None,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    device = db.query(models.Device).filter(
        models.Device.id == device_id,
        models.Device.owner_id == current_user.id
    ).first()

    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    query = db.query(models.TelemetryRecord).filter(
        models.TelemetryRecord.device_id == device_id
    )

    if minutes is not None:
        cutoff = datetime.utcnow() - timedelta(minutes=minutes)
        query = query.filter(
            models.TelemetryRecord.timestamp >= cutoff
        )

    results = query.with_entities(
        models.TelemetryRecord.metric_type,
        func.avg(models.TelemetryRecord.value),
        func.min(models.TelemetryRecord.value),
        func.max(models.TelemetryRecord.value),
        func.count(models.TelemetryRecord.id)
    ).group_by(models.TelemetryRecord.metric_type).all()

    return [
        {
            "metric_type": r[0],
            "avg": r[1] or 0,
            "min": r[2] or 0,
            "max": r[3] or 0,
            "count": r[4]
        }
        for r in results
    ]



# GET /devices/{device_id}/stats/timeseries/grouped - Get time series stats grouped by metric type and time buckets (e.g. 5 min buckets)
@router.get("/devices/{device_id}/stats/timeseries/grouped")
def get_grouped_timeseries(
    device_id: int,
    minutes: int | None = None,
    bucket: int = 5,
    limit: int = 100,
    offset: int = 0,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    device = db.query(models.Device).filter(
        models.Device.id == device_id,
        models.Device.owner_id == current_user.id
    ).first()

    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    query = db.query(models.TelemetryRecord).filter(
        models.TelemetryRecord.device_id == device_id
    )

    if minutes is not None:
        cutoff = datetime.utcnow() - timedelta(minutes=minutes)
        query = query.filter(
            models.TelemetryRecord.timestamp >= cutoff
        )

    # SIMPLE BUCKETING
    bucket_seconds = bucket * 60

    bucket_expr = func.to_timestamp(
        func.floor(
            func.extract('epoch', models.TelemetryRecord.timestamp) / bucket_seconds
        ) * bucket_seconds
    )

    results = query.with_entities(
        models.TelemetryRecord.metric_type,
        bucket_expr.label("bucket"),
        func.avg(models.TelemetryRecord.value),
        func.min(models.TelemetryRecord.value),
        func.max(models.TelemetryRecord.value),
        func.count(models.TelemetryRecord.id)
    ).group_by(
        models.TelemetryRecord.metric_type,
        bucket_expr
    ).order_by(
        models.TelemetryRecord.metric_type,
        bucket_expr
    ).all()

    grouped = defaultdict(list)

    for r in results:
        metric = r[0]

        bucket_time = r[1]

        if bucket_time.tzinfo is not None:
            bucket_time = bucket_time.replace(tzinfo=None)

        grouped[metric].append({
            "bucket_start": bucket_time,
            "avg": r[2],
            "min": r[3],
            "max": r[4],
            "count": r[5]
        })

    for metric in grouped:
        grouped[metric] = sorted(
            grouped[metric],
            key=lambda x: x["bucket_start"]
        )

    # Gap filling
    now = datetime.utcnow()
    bucket_delta = timedelta(minutes=bucket)
    bucket_seconds = bucket * 60

    def align(dt):
        epoch = int(dt.timestamp())
        return datetime.utcfromtimestamp((epoch // bucket_seconds) * bucket_seconds)

    # determine full time window
    if minutes is not None:
        start_time = now - timedelta(minutes=minutes)
    else:
        first_record = db.query(func.min(models.TelemetryRecord.timestamp)).filter(
            models.TelemetryRecord.device_id == device_id
        ).scalar()
        start_time = first_record or now

    start_time = align(start_time)
    end_time = align(now)

    # generate full bucket list
    all_buckets = []
    current = start_time
    while current <= end_time:
        all_buckets.append(current)
        current += bucket_delta

    # fill per metric
    for metric in grouped:
        series = grouped[metric]

        data_map = {
            item["bucket_start"]: item
            for item in series
        }

        filled = []

        for b in all_buckets:
            if b in data_map:
                filled.append(data_map[b])
            else:
                filled.append({
                    "bucket_start": b,
                    "avg": None,
                    "min": None,
                    "max": None,
                    "count": 0
                })

        grouped[metric] = filled

    return grouped
