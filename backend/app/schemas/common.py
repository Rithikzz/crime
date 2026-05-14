"""
Common schemas for pagination and API responses
"""

from pydantic import BaseModel, ConfigDict
from typing import Optional, Any, Generic, TypeVar

T = TypeVar("T")


class PaginationMeta(BaseModel):
    page: int
    per_page: int
    total: int
    total_pages: int


class ApiResponse(BaseModel):
    success: bool = True
    message: str = "Success"
    data: Optional[Any] = None


class PaginatedResponse(BaseModel):
    success: bool = True
    data: list
    meta: PaginationMeta
    message: str = "Success"


class ErrorDetail(BaseModel):
    code: str
    message: str
    field: Optional[str] = None


class ErrorResponse(BaseModel):
    success: bool = False
    error: ErrorDetail


class DashboardStats(BaseModel):
    total_cases: int
    open_cases: int
    under_investigation_cases: int
    awaiting_trial_cases: int
    closed_cases: int
    total_firs: int
    pending_firs: int
    total_criminals: int
    repeat_offenders: int
    total_evidence: int
    pending_evidence: int


class HealthCheck(BaseModel):
    status: str
    version: str
    timestamp: str
