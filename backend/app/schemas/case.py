"""
Case schemas
"""

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import datetime, date, time
from enum import Enum

from .user import UserBrief, DepartmentResponse


class CaseStatus(str, Enum):
    OPEN = "open"
    UNDER_INVESTIGATION = "under_investigation"
    AWAITING_TRIAL = "awaiting_trial"
    CLOSED = "closed"
    ARCHIVED = "archived"


class CasePriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class CaseBase(BaseModel):
    title: str = Field(..., min_length=5, max_length=255)
    description: Optional[str] = None
    case_type: str = Field(..., min_length=2, max_length=50)
    case_priority: CasePriority = CasePriority.MEDIUM
    incident_location: Optional[str] = Field(None, max_length=255)
    city: Optional[str] = Field(None, max_length=100)
    district: Optional[str] = Field(None, max_length=100)
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    incident_date: Optional[date] = None
    incident_time: Optional[time] = None
    court_name: Optional[str] = Field(None, max_length=255)
    court_case_number: Optional[str] = Field(None, max_length=50)
    judge_name: Optional[str] = Field(None, max_length=100)
    hearing_date: Optional[date] = None
    fir_number: Optional[str] = None
    fir_date: Optional[date] = None


class CaseCreate(CaseBase):
    assigned_officer_id: Optional[int] = None
    department_id: Optional[int] = None


class CaseUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=5, max_length=255)
    description: Optional[str] = None
    case_type: Optional[str] = None
    case_priority: Optional[CasePriority] = None
    case_status: Optional[CaseStatus] = None
    assigned_officer_id: Optional[int] = None
    department_id: Optional[int] = None
    incident_location: Optional[str] = None
    city: Optional[str] = None
    district: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    incident_date: Optional[date] = None
    incident_time: Optional[time] = None
    court_name: Optional[str] = None
    court_case_number: Optional[str] = None
    judge_name: Optional[str] = None
    hearing_date: Optional[date] = None
    verdict: Optional[str] = None
    closure_notes: Optional[str] = None


class CaseStatusUpdate(BaseModel):
    case_status: CaseStatus
    closure_notes: Optional[str] = None


class CaseAssign(BaseModel):
    assigned_officer_id: int
    notes: Optional[str] = None


class CaseClose(BaseModel):
    verdict: str
    closure_notes: Optional[str] = None


class CaseResponse(CaseBase):
    case_id: int
    case_number: str
    case_status: CaseStatus
    created_by: int
    assigned_officer_id: Optional[int] = None
    department_id: Optional[int] = None
    verdict: Optional[str] = None
    closure_date: Optional[date] = None
    closure_notes: Optional[str] = None
    is_linked_to_fir: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class CaseDetailResponse(CaseResponse):
    created_by_user: Optional[UserBrief] = None
    assigned_officer: Optional[UserBrief] = None
    department: Optional[DepartmentResponse] = None

    model_config = ConfigDict(from_attributes=True)


class CaseListResponse(BaseModel):
    case_id: int
    case_number: str
    title: str
    case_type: str
    case_status: CaseStatus
    case_priority: CasePriority
    incident_location: Optional[str] = None
    city: Optional[str] = None
    incident_date: Optional[date] = None
    created_at: datetime
    assigned_officer: Optional[UserBrief] = None

    model_config = ConfigDict(from_attributes=True)


class CaseNoteBase(BaseModel):
    title: Optional[str] = Field(None, max_length=200)
    content: str = Field(..., min_length=1)
    note_type: str = Field(default="general", max_length=50)
    is_confidential: bool = False


class CaseNoteCreate(CaseNoteBase):
    case_id: int


class CaseNoteUpdate(BaseModel):
    title: Optional[str] = Field(None, max_length=200)
    content: Optional[str] = Field(None, min_length=1)
    note_type: Optional[str] = None
    is_confidential: Optional[bool] = None


class CaseNoteResponse(CaseNoteBase):
    note_id: int
    case_id: int
    officer_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class CaseTimelineResponse(BaseModel):
    timeline_id: int
    case_id: int
    officer_id: Optional[int] = None
    action_type: str
    description: Optional[str] = None
    entity_type: Optional[str] = None
    entity_id: Optional[int] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CaseCriminalBase(BaseModel):
    criminal_id: int
    role_in_case: str = Field(default="accused", max_length=50)
    is_primary: bool = False
    arrest_date: Optional[date] = None
    bail_status: Optional[str] = Field(default=None, max_length=50)


class CaseCriminalCreate(CaseCriminalBase):
    pass


class CaseCriminalResponse(CaseCriminalBase):
    id: int
    case_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
