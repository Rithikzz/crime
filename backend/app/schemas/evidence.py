from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class EvidenceBase(BaseModel):
    description: Optional[str] = None
    evidence_type: str
    location_found: Optional[str] = None
    collected_date: Optional[str] = None
    status: str = "collected"
    storage_location: Optional[str] = None


class EvidenceCreate(EvidenceBase):
    case_id: int


class EvidenceUpdate(BaseModel):
    description: Optional[str] = None
    evidence_type: Optional[str] = None
    location_found: Optional[str] = None
    collected_date: Optional[str] = None
    status: Optional[str] = None
    storage_location: Optional[str] = None
    lab_results: Optional[str] = None


class EvidenceStatusUpdate(BaseModel):
    status: str
    notes: Optional[str] = None


class EvidenceTransfer(BaseModel):
    to_location: str
    notes: Optional[str] = None


class EvidenceResponse(EvidenceBase):
    evidence_id: int
    case_id: int
    barcode: str
    lab_results: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class EvidenceCustodyLogBase(BaseModel):
    custodian_id: int
    custody_action: str
    from_location: Optional[str] = None
    to_location: Optional[str] = None
    notes: Optional[str] = None


class EvidenceCustodyLogCreate(EvidenceCustodyLogBase):
    evidence_id: int


class EvidenceCustodyLogResponse(EvidenceCustodyLogBase):
    log_id: int
    evidence_id: int
    timestamp: Optional[datetime] = None

    class Config:
        from_attributes = True
