from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class SuspectBase(BaseModel):
    first_name: str
    last_name: str
    date_of_birth: Optional[str] = None
    gender: Optional[str] = None
    nationality: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    photo_url: Optional[str] = None
    criminal_history: Optional[str] = None


class SuspectCreate(SuspectBase):
    pass


class SuspectUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    date_of_birth: Optional[str] = None
    gender: Optional[str] = None
    nationality: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    photo_url: Optional[str] = None
    criminal_history: Optional[str] = None


class SuspectResponse(SuspectBase):
    suspect_id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class CaseSuspectBase(BaseModel):
    suspect_id: int
    role_in_case: str = "suspect"
    arrest_date: Optional[str] = None
    bail_status: Optional[str] = None
    is_primary: bool = False


class CaseSuspectCreate(CaseSuspectBase):
    case_id: int


class CaseSuspectResponse(BaseModel):
    id: int
    case_id: int
    suspect_id: int
    role_in_case: str
    arrest_date: Optional[str] = None
    bail_status: Optional[str] = None
    is_primary: bool
    created_at: Optional[datetime] = None
    suspect: SuspectResponse

    class Config:
        from_attributes = True
