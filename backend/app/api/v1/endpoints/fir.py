"""
FIR (First Information Report) endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import or_
from typing import List, Optional
from math import ceil
from datetime import datetime
import random
import string

from ....db.session import get_db
from ....core.security import get_current_user, require_roles
from ....models.user import User
from ....models.fir import FIR, FIRStatus
from ....models.case import Case
from ....schemas.fir import (
    FIRCreate,
    FIRUpdate,
    FIRVerify,
    FIRResponse,
    FIRListResponse
)
from ....schemas.common import PaginatedResponse, PaginationMeta, ApiResponse

router = APIRouter(prefix="/fir", tags=["FIR"])


def generate_fir_number() -> str:
    """Generate unique FIR number"""
    year = datetime.now().year
    random_num = ''.join(random.choices(string.digits, k=6))
    return f"FIR-{year}-{random_num}"


@router.get("", response_model=PaginatedResponse)
async def list_firs(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
    status: Optional[str] = None,
    incident_type: Optional[str] = None,
    is_verified: Optional[bool] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List all FIRs with pagination and filters"""
    query = db.query(FIR)
    
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            or_(
                FIR.fir_number.ilike(search_term),
                FIR.reporter_name.ilike(search_term),
                FIR.incident_location.ilike(search_term),
                FIR.incident_description.ilike(search_term)
            )
        )
    
    if status:
        query = query.filter(FIR.status == status)
    
    if incident_type:
        query = query.filter(FIR.incident_type == incident_type)
    
    if is_verified is not None:
        query = query.filter(FIR.is_verified == is_verified)
    
    total = query.count()
    total_pages = ceil(total / per_page) if total > 0 else 1
    
    firs = query.order_by(FIR.created_at.desc()).offset(
        (page - 1) * per_page
    ).limit(per_page).all()
    
    return PaginatedResponse(
        data=[FIRListResponse.model_validate(f) for f in firs],
        meta=PaginationMeta(
            page=page,
            per_page=per_page,
            total=total,
            total_pages=total_pages
        ),
        message="FIRs retrieved successfully"
    )


@router.post("", response_model=FIRResponse, status_code=status.HTTP_201_CREATED)
async def create_fir(
    fir_data: FIRCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new FIR"""
    fir_number = generate_fir_number()
    
    fir = FIR(
        fir_number=fir_number,
        reported_by=current_user.user_id,
        **fir_data.model_dump()
    )
    
    db.add(fir)
    db.commit()
    db.refresh(fir)
    
    return fir


@router.get("/{fir_id}", response_model=FIRResponse)
async def get_fir(
    fir_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get FIR by ID"""
    fir = db.query(FIR).filter(FIR.fir_id == fir_id).first()
    
    if not fir:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="FIR not found"
        )
    
    return fir


@router.get("/number/{fir_number}", response_model=FIRResponse)
async def get_fir_by_number(
    fir_number: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get FIR by FIR number"""
    fir = db.query(FIR).filter(FIR.fir_number == fir_number).first()
    
    if not fir:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="FIR not found"
        )
    
    return fir


@router.put("/{fir_id}", response_model=FIRResponse)
async def update_fir(
    fir_id: int,
    fir_data: FIRUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update FIR details"""
    fir = db.query(FIR).filter(FIR.fir_id == fir_id).first()
    
    if not fir:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="FIR not found"
        )
    
    if fir.status == FIRStatus.CLOSED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot update closed FIR"
        )
    
    update_data = fir_data.model_dump(exclude_unset=True)
    
    for field, value in update_data.items():
        setattr(fir, field, value)
    
    db.commit()
    db.refresh(fir)
    
    return fir


@router.patch("/{fir_id}/verify", response_model=FIRResponse)
async def verify_fir(
    fir_id: int,
    verification: FIRVerify,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "investigation_officer", "department_head"))
):
    """Verify FIR"""
    fir = db.query(FIR).filter(FIR.fir_id == fir_id).first()
    
    if not fir:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="FIR not found"
        )
    
    if verification.is_verified and fir.status == FIRStatus.PENDING:
        fir.status = FIRStatus.VERIFIED
    
    fir.is_verified = verification.is_verified
    fir.verified_by = current_user.user_id
    fir.verified_at = datetime.utcnow()
    fir.verification_notes = verification.verification_notes
    
    db.commit()
    db.refresh(fir)
    
    return fir


@router.post("/{fir_id}/assign-case", response_model=FIRResponse)
async def assign_case_to_fir(
    fir_id: int,
    case_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Assign a case to FIR"""
    fir = db.query(FIR).filter(FIR.fir_id == fir_id).first()
    
    if not fir:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="FIR not found"
        )
    
    case = db.query(Case).filter(Case.case_id == case_id).first()
    if not case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Case not found"
        )
    
    fir.case_id = case_id
    fir.status = FIRStatus.ASSIGNED
    db.commit()
    db.refresh(fir)
    
    return fir


@router.patch("/{fir_id}/close", response_model=FIRResponse)
async def close_fir(
    fir_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "department_head"))
):
    """Close FIR"""
    fir = db.query(FIR).filter(FIR.fir_id == fir_id).first()
    
    if not fir:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="FIR not found"
        )
    
    fir.status = FIRStatus.CLOSED
    db.commit()
    db.refresh(fir)
    
    return fir
