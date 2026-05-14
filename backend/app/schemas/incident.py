from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class IncidentBase(BaseModel):
    incident_type: str
    location_text: Optional[str] = None
    latitude: Optional[str] = None
    longitude: Optional[str] = None
    incident_date: str
    incident_time: Optional[str] = None
    description: Optional[str] = None
    reported_by: Optional[str] = None
    reporter_phone: Optional[str] = None
    reporter_address: Optional[str] = None


class IncidentCreate(IncidentBase):
    case_id: Optional[int] = None


class IncidentUpdate(BaseModel):
    incident_type: Optional[str] = None
    location_text: Optional[str] = None
    latitude: Optional[str] = None
    longitude: Optional[str] = None
    incident_date: Optional[str] = None
    incident_time: Optional[str] = None
    description: Optional[str] = None
    reported_by: Optional[str] = None
    reporter_phone: Optional[str] = None
    reporter_address: Optional[str] = None
    is_verified: Optional[bool] = None


class IncidentResponse(IncidentBase):
    incident_id: int
    case_id: Optional[int] = None
    is_verified: bool
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
