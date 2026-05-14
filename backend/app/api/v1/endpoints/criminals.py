"""
Criminal and Evidence endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import or_, desc
from typing import List, Optional
from math import ceil
from datetime import datetime, date
import random
import string

from ....db.session import get_db
from ....core.security import get_current_user, require_roles
from ....models.user import User
from ....models.criminal import Criminal, Evidence, EvidenceCustody
from ....models.case import Case
from ....schemas.criminal import (
    CriminalCreate,
    CriminalUpdate,
    CriminalResponse,
    CriminalBrief,
    EvidenceCreate,
    EvidenceUpdate,
    EvidenceResponse,
    EvidenceCustodyCreate,
    EvidenceCustodyResponse
)
from ....schemas.common import PaginatedResponse, PaginationMeta, ApiResponse

router = APIRouter(prefix="/criminals", tags=["Criminals"])
evidence_router = APIRouter(prefix="/evidence", tags=["Evidence"])


def generate_barcode() -> str:
    """Generate unique evidence barcode"""
    chars = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
    return f"EVD-{chars}"


# Criminal endpoints
@router.get("", response_model=PaginatedResponse)
async def list_criminals(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
    status: Optional[str] = None,
    is_repeat_offender: Optional[bool] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List all criminals with pagination and filters"""
    query = db.query(Criminal)
    
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            or_(
                Criminal.first_name.ilike(search_term),
                Criminal.last_name.ilike(search_term),
                Criminal.full_name.ilike(search_term),
                Criminal.phone.ilike(search_term),
                Criminal.aadhar_number.ilike(search_term)
            )
        )
    
    if status:
        query = query.filter(Criminal.status == status)
    
    if is_repeat_offender is not None:
        query = query.filter(Criminal.is_repeat_offender == is_repeat_offender)
    
    total = query.count()
    total_pages = ceil(total / per_page) if total > 0 else 1
    
    criminals = query.order_by(desc(Criminal.created_at)).offset(
        (page - 1) * per_page
    ).limit(per_page).all()
    
    return PaginatedResponse(
        data=[CriminalBrief.model_validate(c) for c in criminals],
        meta=PaginationMeta(
            page=page,
            per_page=per_page,
            total=total,
            total_pages=total_pages
        ),
        message="Criminals retrieved successfully"
    )


@router.post("", response_model=CriminalResponse, status_code=status.HTTP_201_CREATED)
async def create_criminal(
    criminal_data: CriminalCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new criminal record"""
    criminal = Criminal(
        recorded_by=current_user.user_id,
        full_name=f"{criminal_data.first_name} {criminal_data.last_name}",
        **criminal_data.model_dump()
    )
    
    db.add(criminal)
    db.commit()
    db.refresh(criminal)
    
    return criminal


@router.get("/{criminal_id}", response_model=CriminalResponse)
async def get_criminal(
    criminal_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get criminal by ID"""
    criminal = db.query(Criminal).filter(Criminal.criminal_id == criminal_id).first()
    
    if not criminal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Criminal not found"
        )
    
    return criminal


@router.put("/{criminal_id}", response_model=CriminalResponse)
async def update_criminal(
    criminal_id: int,
    criminal_data: CriminalUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update criminal details"""
    criminal = db.query(Criminal).filter(Criminal.criminal_id == criminal_id).first()
    
    if not criminal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Criminal not found"
        )
    
    update_data = criminal_data.model_dump(exclude_unset=True)
    
    if "first_name" in update_data or "last_name" in update_data:
        first = update_data.get("first_name", criminal.first_name)
        last = update_data.get("last_name", criminal.last_name)
        update_data["full_name"] = f"{first} {last}"
    
    for field, value in update_data.items():
        setattr(criminal, field, value)
    
    db.commit()
    db.refresh(criminal)
    
    return criminal


@router.get("/{criminal_id}/history", response_model=List)
async def get_criminal_history(
    criminal_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get criminal case history"""
    criminal = db.query(Criminal).filter(Criminal.criminal_id == criminal_id).first()
    
    if not criminal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Criminal not found"
        )
    
    from ....models.case import CaseCriminal
    from ....models.case import Case
    
    case_criminals = db.query(CaseCriminal).filter(
        CaseCriminal.criminal_id == criminal_id
    ).all()
    
    history = []
    for cc in case_criminals:
        case = db.query(Case).filter(Case.case_id == cc.case_id).first()
        if case:
            history.append({
                "case_number": case.case_number,
                "title": case.title,
                "case_type": case.case_type,
                "case_status": case.case_status.value if case.case_status else case.case_status,
                "role_in_case": cc.role_in_case,
                "arrest_date": cc.arrest_date,
                "verdict": case.verdict,
                "closure_date": case.closure_date
            })
    
    return history


# Evidence endpoints
@evidence_router.get("", response_model=PaginatedResponse)
async def list_evidence(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    case_id: Optional[int] = None,
    status: Optional[str] = None,
    evidence_type: Optional[str] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List all evidence items"""
    query = db.query(Evidence)
    
    if case_id:
        query = query.filter(Evidence.case_id == case_id)
    
    if status:
        query = query.filter(Evidence.status == status)
    
    if evidence_type:
        query = query.filter(Evidence.evidence_type == evidence_type)
    
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            or_(
                Evidence.barcode.ilike(search_term),
                Evidence.description.ilike(search_term)
            )
        )
    
    total = query.count()
    total_pages = ceil(total / per_page) if total > 0 else 1
    
    evidence = query.order_by(desc(Evidence.created_at)).offset(
        (page - 1) * per_page
    ).limit(per_page).all()
    
    return PaginatedResponse(
        data=[EvidenceResponse.model_validate(e) for e in evidence],
        meta=PaginationMeta(
            page=page,
            per_page=per_page,
            total=total,
            total_pages=total_pages
        ),
        message="Evidence retrieved successfully"
    )


@evidence_router.post("", response_model=EvidenceResponse, status_code=status.HTTP_201_CREATED)
async def create_evidence(
    evidence_data: EvidenceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Register new evidence"""
    case = db.query(Case).filter(Case.case_id == evidence_data.case_id).first()
    if not case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Case not found"
        )
    
    barcode = generate_barcode()
    
    evidence = Evidence(
        barcode=barcode,
        collected_by=current_user.user_id,
        current_custodian=current_user.user_id,
        last_custody_transfer=datetime.utcnow(),
        **evidence_data.model_dump()
    )
    
    db.add(evidence)
    db.commit()
    db.refresh(evidence)
    
    custody_log = EvidenceCustody(
        evidence_id=evidence.evidence_id,
        custodian_id=current_user.user_id,
        custody_action="collected",
        to_location=evidence.storage_location or "Evidence Room"
    )
    db.add(custody_log)
    db.commit()
    
    return evidence


@evidence_router.get("/{evidence_id}", response_model=EvidenceResponse)
async def get_evidence(
    evidence_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get evidence by ID"""
    evidence = db.query(Evidence).filter(Evidence.evidence_id == evidence_id).first()
    
    if not evidence:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Evidence not found"
        )
    
    return evidence


@evidence_router.get("/barcode/{barcode}", response_model=EvidenceResponse)
async def get_evidence_by_barcode(
    barcode: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get evidence by barcode"""
    evidence = db.query(Evidence).filter(Evidence.barcode == barcode).first()
    
    if not evidence:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Evidence not found"
        )
    
    return evidence


@evidence_router.put("/{evidence_id}", response_model=EvidenceResponse)
async def update_evidence(
    evidence_id: int,
    evidence_data: EvidenceUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update evidence details"""
    evidence = db.query(Evidence).filter(Evidence.evidence_id == evidence_id).first()
    
    if not evidence:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Evidence not found"
        )
    
    update_data = evidence_data.model_dump(exclude_unset=True)
    
    for field, value in update_data.items():
        setattr(evidence, field, value)
    
    db.commit()
    db.refresh(evidence)
    
    return evidence


@evidence_router.post("/{evidence_id}/transfer", response_model=EvidenceCustodyResponse)
async def transfer_evidence(
    evidence_id: int,
    transfer_data: EvidenceCustodyCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Transfer evidence custody"""
    evidence = db.query(Evidence).filter(Evidence.evidence_id == evidence_id).first()
    
    if not evidence:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Evidence not found"
        )
    
    custody_log = EvidenceCustody(
        evidence_id=evidence_id,
        custodian_id=current_user.user_id,
        **transfer_data.model_dump()
    )
    
    evidence.current_custodian = current_user.user_id
    evidence.last_custody_transfer = datetime.utcnow()
    if transfer_data.to_location:
        evidence.storage_location = transfer_data.to_location
    
    db.add(custody_log)
    db.commit()
    db.refresh(custody_log)
    
    return custody_log


@evidence_router.get("/{evidence_id}/custody", response_model=List[EvidenceCustodyResponse])
async def get_evidence_custody_chain(
    evidence_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get evidence custody chain"""
    evidence = db.query(Evidence).filter(Evidence.evidence_id == evidence_id).first()
    
    if not evidence:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Evidence not found"
        )
    
    return db.query(EvidenceCustody).filter(
        EvidenceCustody.evidence_id == evidence_id
    ).order_by(desc(EvidenceCustody.received_at)).all()


@evidence_router.post("/{evidence_id}/lab-submit", response_model=EvidenceResponse)
async def submit_to_lab(
    evidence_id: int,
    lab_location: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Submit evidence to forensic lab"""
    evidence = db.query(Evidence).filter(Evidence.evidence_id == evidence_id).first()
    
    if not evidence:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Evidence not found"
        )
    
    evidence.status = "sent_for_analysis"
    
    custody_log = EvidenceCustody(
        evidence_id=evidence_id,
        custodian_id=current_user.user_id,
        custody_action="sent_to_lab",
        from_location=evidence.storage_location,
        to_location=lab_location
    )
    
    db.add(custody_log)
    db.commit()
    db.refresh(evidence)
    
    return evidence


@evidence_router.post("/{evidence_id}/lab-result", response_model=EvidenceResponse)
async def add_lab_result(
    evidence_id: int,
    lab_results: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Add forensic lab results"""
    evidence = db.query(Evidence).filter(Evidence.evidence_id == evidence_id).first()
    
    if not evidence:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Evidence not found"
        )
    
    evidence.lab_results = lab_results
    evidence.status = "analyzed"
    evidence.analysis_date = date.today()
    
    db.commit()
    db.refresh(evidence)
    
    return evidence
