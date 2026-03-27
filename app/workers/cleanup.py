from sqlalchemy.orm import Session
from sqlalchemy import func, select

from app import models
from app.database import SessionLocal

MAX_RECORDS_PER_DEVICE = 1000 # Max telemetry records to keep per device (oldest records will be deleted when limit is exceeded)

# Start cleanup process for telemetry
def cleanup_telemetry():
    db: Session = SessionLocal()

    try:
        devices = db.query(models.Device).all()

        for device in devices:
            device_id = device.id
            count = db.query(func.count(models.TelemetryRecord.id)).filter(
                models.TelemetryRecord.device_id == device_id
            ).scalar()

            if count > MAX_RECORDS_PER_DEVICE:
                excess = count - MAX_RECORDS_PER_DEVICE

                subquery = (
                    select(models.TelemetryRecord.id)
                    .where(models.TelemetryRecord.device_id == device_id)
                    .order_by(models.TelemetryRecord.timestamp.asc())
                    .limit(excess)
                )

                db.query(models.TelemetryRecord).filter(
                    models.TelemetryRecord.id.in_(subquery)
                ).delete(synchronize_session=False)

        db.commit()
        print(f"{'\033[92m'}INFO{'\033[0m'}:\t[Worker] Cleanup completed")

    except Exception as e:
        print(f"{'\033[91m'}FAIL{'\033[0m'}:\t[Worker] Error:", e)
        db.rollback()

    finally:
        db.close()