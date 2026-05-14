"""
FIR (First Information Report) schemas
"""

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import datetime, date, time
from enum import Enum


class IncidentType(str, Enum):
    THEFT = "theft"
    ASSAULT = "assault"
    ROBBERY = "robbery"
    BURGLARY = "burglary"
    FRAUD = "fraud"
    CYBERCRIME = "cybercrime"
    HOMICIDE = "homicide"
    KIDNAPPING = "kidnapping"
    VANDALISM = "vandalism"
    DRUG_OFFENSE = "drug_offense"
    SEXUAL_OFFENSE = "sexual_offense"
    OTHER = "other"


class FIRStatus(str, Enum):
    PENDING = "pending"
    VERIFIED = "verified"
    ASSIGNED = "assigned"
    CLOSED = "closed"


class FIRBase(BaseModel):
    incident_type: IncidentType
    incident_date: date
    incident_time: Optional[time] = None
    incident_description: str = Field(..., min_length=10)
    incident_location: str = Field(..., min_length=5)
    city: Optional[str] = Field(None, max_length=100)
    district: Optional[str] = Field(None, max_length=100)
    pincode: Optional[str] = Field(None, max_length=10)
    latitude: Optional[str] = Field(None, max_length=20)
    longitude: Optional[str] = Field(None, max_length=20)
    reporter_name: str = Field(..., min_length=2)
    reporter_phone: Optional[str] = Field(None, max_length=20)
    reporter_email: Optional[str] = Field(None, max_length=100)
    reporter_address: Optional[str] = Field(None, max_length=255)
    reporter_relationship: Optional[str] = Field(None, max_length=50)
    reporting_station: Optional[str] = Field(None, max_length=100)


class FIRCreate(FIRBase):
    pass


class FIRUpdate(BaseModel):
    incident_type: Optional[IncidentType] = None
    incident_date: Optional[date] = None
    incident_time: Optional[time] = None
    incident_description: Optional[str] = None
    incident_location: Optional[str] = None
    city: Optional[str] = None
    district: Optional[str] = None
    pincode: Optional[str] = None
    latitude: Optional[str] = None
    longitude: Optional[str] = None
    reporter_name: Optional[str] = None
    reporter_phone: Optional[str] = None
    reporter_email: Optional[str] = None
    reporter_address: Optional[str] = None
    reporter_relationship: Optional[str] = None
    reporting_station: Optional[str] = None


class FIRVerify(BaseModel):
    is_verified: bool
    verification_notes: Optional[str] = None


class FIRResponse(FIRBase):
    fir_id: int
    fir_number: str
    status: FIRStatus
    is_verified: bool
    verified_by: Optional[int] = None
    verified_at: Optional[datetime] = None
    verification_notes: Optional[str] = None
    case_id: Optional[int] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class FIRListResponse(BaseModel):
    fir_id: int
    fir_number: str
    incident_type: IncidentType
    incident_date: date
    incident_location: str
    reporter_name: str
    status: FIRStatus
    is_verified: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
