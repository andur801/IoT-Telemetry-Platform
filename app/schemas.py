from pydantic import BaseModel, EmailStr, RootModel
from datetime import datetime

# Schemas for endpoint requests
# --- Schemas for Auth ---

class UserLogin(BaseModel):
    email: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str

# --- Schemas for User ---

class UserCreate(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    email: str
    created_at: datetime

    class Config:
        from_attributes = True  # For SQLAlchemy compatibility

class UserPublic(BaseModel):
    id: int
    email: str

    class Config:
        from_attributes = True

# --- Schemas for Device ---

class DeviceCreate(BaseModel):
    name: str
    ip_address: str
    device_type: str


class DeviceResponse(BaseModel):
    id: int
    name: str
    ip_address: str
    device_type: str | None
    owner_id: int
    api_key: str
    last_seen: datetime
    status: str

    class Config:
        from_attributes = True

# --- Schemas for TelemetryRecord ---

class TelemetryCreate(BaseModel):
    metric_type: str
    value: float

class TelemetryResponse(BaseModel):
    id: int
    device_id: int
    metric_type: str
    value: float
    timestamp: datetime

    class Config:
        from_attributes = True

class TelemetryStats(BaseModel):
    avg: float | None
    min: float | None
    max: float | None
    count: int

class MetricStats(BaseModel):
    metric_type: str
    avg: float | None
    min: float | None
    max: float | None
    count: int

class TimeBucketStats(BaseModel):
    bucket_start: datetime
    bucket_end: datetime
    avg: float | None
    min: float | None
    max: float | None
    count: int

class TimeBucketMetricStats(BaseModel):
    bucket_start: datetime
    avg: float | None
    min: float | None
    max: float | None
    count: int

class GroupedTimeSeriesResponse(RootModel[dict[str, list[TimeBucketMetricStats]]]):
    pass