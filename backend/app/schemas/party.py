from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class VictimBase(BaseModel):
    first_name: str
    last_name: str
    date_of_birth: Optional[str] = None
    gender: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    statement: Optional[str] = None


class VictimCreate(VictimBase):
    case_id: int


class VictimUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    date_of_birth: Optional[str] = None
    gender: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    statement: Optional[str] = None


class VictimResponse(VictimBase):
    victim_id: int
    case_id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class WitnessBase(BaseModel):
    first_name: str
    last_name: str
    phone: Optional[str] = None
    address: Optional[str] = None
    statement: Optional[str] = None
    is_anonymous: bool = False


class WitnessCreate(WitnessBase):
    case_id: int


class WitnessUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    statement: Optional[str] = None
    is_anonymous: Optional[bool] = None


class WitnessResponse(WitnessBase):
    witness_id: int
    case_id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class CaseNoteBase(BaseModel):
    note_type: str = "general"
    content: str
    is_confidential: bool = False


class CaseNoteCreate(CaseNoteBase):
    case_id: int


class CaseNoteUpdate(BaseModel):
    note_type: Optional[str] = None
    content: Optional[str] = None
    is_confidential: Optional[bool] = None


class CaseNoteResponse(CaseNoteBase):
    note_id: int
    case_id: int
    officer_id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class DocumentBase(BaseModel):
    document_type: Optional[str] = None
    file_name: str
    file_path: str
    file_size: Optional[int] = None
    mime_type: Optional[str] = None
    description: Optional[str] = None


class DocumentCreate(DocumentBase):
    case_id: int


class DocumentResponse(DocumentBase):
    document_id: int
    case_id: int
    uploaded_by: int
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True
