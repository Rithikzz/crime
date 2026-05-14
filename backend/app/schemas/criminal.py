"""
Criminal and Evidence schemas
"""

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import datetime, date
from enum import Enum


class Gender(str, Enum):
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"


class CriminalBase(BaseModel):
    first_name: str = Field(..., min_length=1, max_length=50)
    last_name: str = Field(..., min_length=1, max_length=50)
    date_of_birth: Optional[date] = None
    gender: Optional[str] = None
    nationality: Optional[str] = Field(None, max_length=50)
    height_cm: Optional[int] = Field(None, ge=30, le=250)
    weight_kg: Optional[float] = Field(None, ge=1, le=500)
    build_type: Optional[str] = Field(None, max_length=30)
    hair_color: Optional[str] = Field(None, max_length=30)
    eye_color: Optional[str] = Field(None, max_length=30)
    visible_marks: Optional[str] = None
    photo_url: Optional[str] = Field(None, max_length=500)
    aadhar_number: Optional[str] = Field(None, max_length=12)
    pan_number: Optional[str] = Field(None, max_length=10)
    passport_number: Optional[str] = Field(None, max_length=20)
    driving_license: Optional[str] = Field(None, max_length=20)
    phone: Optional[str] = Field(None, max_length=20)
    email: Optional[str] = Field(None, max_length=100)
    address: Optional[str] = Field(None, max_length=255)
    permanent_address: Optional[str] = None
    occupation: Optional[str] = Field(None, max_length=100)
    employer_name: Optional[str] = Field(None, max_length=200)
    criminal_history: Optional[str] = None
    previous_cases_count: int = 0
    is_repeat_offender: bool = False


class CriminalCreate(CriminalBase):
    pass


class CriminalUpdate(BaseModel):
    first_name: Optional[str] = Field(None, min_length=1, max_length=50)
    last_name: Optional[str] = Field(None, min_length=1, max_length=50)
    date_of_birth: Optional[date] = None
    gender: Optional[str] = None
    nationality: Optional[str] = Field(None, max_length=50)
    height_cm: Optional[int] = Field(None, ge=30, le=250)
    weight_kg: Optional[float] = Field(None, ge=1, le=500)
    build_type: Optional[str] = Field(None, max_length=30)
    hair_color: Optional[str] = Field(None, max_length=30)
    eye_color: Optional[str] = Field(None, max_length=30)
    visible_marks: Optional[str] = None
    photo_url: Optional[str] = Field(None, max_length=500)
    aadhar_number: Optional[str] = Field(None, max_length=12)
    pan_number: Optional[str] = Field(None, max_length=10)
    passport_number: Optional[str] = Field(None, max_length=20)
    driving_license: Optional[str] = Field(None, max_length=20)
    phone: Optional[str] = Field(None, max_length=20)
    email: Optional[str] = Field(None, max_length=100)
    address: Optional[str] = Field(None, max_length=255)
    permanent_address: Optional[str] = None
    occupation: Optional[str] = Field(None, max_length=100)
    employer_name: Optional[str] = Field(None, max_length=200)
    criminal_history: Optional[str] = None
    previous_cases_count: Optional[int] = None
    is_repeat_offender: Optional[bool] = None
    status: Optional[str] = None


class CriminalResponse(CriminalBase):
    criminal_id: int
    full_name: Optional[str] = None
    status: str
    fingerprint_id: Optional[str] = None
    recorded_by: Optional[int] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class CriminalBrief(BaseModel):
    criminal_id: int
    full_name: Optional[str] = None
    phone: Optional[str] = None
    status: str
    is_repeat_offender: bool

    model_config = ConfigDict(from_attributes=True)


class CaseCriminalCreate(BaseModel):
    criminal_id: int
    role_in_case: str = "accused"
    is_primary: bool = False
    arrest_date: Optional[date] = None
    bail_status: Optional[str] = None


class CaseCriminalResponse(BaseModel):
    id: int
    case_id: int
    criminal_id: int
    role_in_case: str
    is_primary: bool
    arrest_date: Optional[date] = None
    bail_status: Optional[str] = None
    criminal: CriminalBrief

    model_config = ConfigDict(from_attributes=True)


class EvidenceBase(BaseModel):
    description: str = Field(..., min_length=3, max_length=255)
    evidence_type: str = Field(..., max_length=50)
    location_found: Optional[str] = Field(None, max_length=255)
    latitude: Optional[str] = Field(None, max_length=20)
    longitude: Optional[str] = Field(None, max_length=20)
    collected_date: Optional[date] = None
    collection_method: Optional[str] = Field(None, max_length=100)
    storage_location: Optional[str] = Field(None, max_length=100)
    storage_shelf: Optional[str] = Field(None, max_length=50)


class EvidenceCreate(EvidenceBase):
    case_id: int


class EvidenceUpdate(BaseModel):
    description: Optional[str] = None
    evidence_type: Optional[str] = None
    location_found: Optional[str] = None
    latitude: Optional[str] = None
    longitude: Optional[str] = None
    collected_date: Optional[date] = None
    collection_method: Optional[str] = None
    status: Optional[str] = None
    storage_location: Optional[str] = None
    storage_shelf: Optional[str] = None
    lab_results: Optional[str] = None


class EvidenceResponse(EvidenceBase):
    evidence_id: int
    case_id: int
    barcode: str
    evidence_number: Optional[str] = None
    status: str
    collected_by: int
    current_custodian: Optional[int] = None
    last_custody_transfer: Optional[datetime] = None
    lab_results: Optional[str] = None
    analysis_date: Optional[date] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class EvidenceCustodyCreate(BaseModel):
    custody_action: str
    from_location: Optional[str] = None
    to_location: Optional[str] = None
    notes: Optional[str] = None


class EvidenceCustodyResponse(BaseModel):
    custody_id: int
    evidence_id: int
    custodian_id: int
    custody_action: str
    from_location: Optional[str] = None
    to_location: Optional[str] = None
    notes: Optional[str] = None
    received_at: datetime

    model_config = ConfigDict(from_attributes=True)
