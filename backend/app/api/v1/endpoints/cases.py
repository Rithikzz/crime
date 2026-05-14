"""
Case management endpoints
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
from ....models.case import Case, CaseStatus, CasePriority, CaseNote, CaseCriminal, CaseTimeline
from ....schemas.case import (
    CaseCreate,
    CaseUpdate,
    CaseStatusUpdate,
    CaseAssign,
    CaseClose,
    CaseResponse,
    CaseDetailResponse,
    CaseListResponse,
    CaseNoteCreate,
    CaseNoteUpdate,
    CaseNoteResponse,
    CaseTimelineResponse,
    CaseCriminalCreate,
    CaseCriminalResponse
)
from ....schemas.criminal import CriminalBrief
from ....schemas.common import PaginatedResponse, PaginationMeta, ApiResponse

router = APIRouter(prefix="/cases", tags=["Cases"])


def generate_case_number() -> str:
    """Generate unique case number"""
    year = datetime.now().year
    random_num = ''.join(random.choices(string.digits, k=6))
    return f"CASE-{year}-{random_num}"


def log_timeline(
    db: Session,
    case_id: int,
    officer_id: int,
    action_type: str,
    description: str = None,
    entity_type: str = None,
    entity_id: int = None
):
    """Add entry to case timeline"""
    timeline = CaseTimeline(
        case_id=case_id,
        officer_id=officer_id,
        action_type=action_type,
        description=description,
        entity_type=entity_type,
        entity_id=entity_id
    )
    db.add(timeline)
    db.commit()


@router.get("", response_model=PaginatedResponse)
async def list_cases(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
    case_status: Optional[str] = None,
    case_type: Optional[str] = None,
    case_priority: Optional[str] = None,
    assigned_officer_id: Optional[int] = None,
    department_id: Optional[int] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List all cases with pagination and filters"""
    query = db.query(Case).options(
        joinedload(Case.assigned_officer)
    )
    
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            or_(
                Case.case_number.ilike(search_term),
                Case.title.ilike(search_term),
                Case.description.ilike(search_term)
            )
        )
    
    if case_status:
        query = query.filter(Case.case_status == case_status)
    
    if case_type:
        query = query.filter(Case.case_type == case_type)
    
    if case_priority:
        query = query.filter(Case.case_priority == case_priority)
    
    if assigned_officer_id:
        query = query.filter(Case.assigned_officer_id == assigned_officer_id)
    
    if department_id:
        query = query.filter(Case.department_id == department_id)
    
    total = query.count()
    total_pages = ceil(total / per_page) if total > 0 else 1
    
    cases = query.order_by(Case.created_at.desc()).offset(
        (page - 1) * per_page
    ).limit(per_page).all()
    
    return PaginatedResponse(
        data=[CaseListResponse.model_validate(c) for c in cases],
        meta=PaginationMeta(
            page=page,
            per_page=per_page,
            total=total,
            total_pages=total_pages
        ),
        message="Cases retrieved successfully"
    )


@router.post("", response_model=CaseDetailResponse, status_code=status.HTTP_201_CREATED)
async def create_case(
    case_data: CaseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new case"""
    case_number = generate_case_number()
    
    case = Case(
        case_number=case_number,
        created_by=current_user.user_id,
        **case_data.model_dump()
    )
    
    db.add(case)
    db.commit()
    db.refresh(case)
    
    log_timeline(
        db=db,
        case_id=case.case_id,
        officer_id=current_user.user_id,
        action_type="CASE_CREATED",
        description=f"Case {case_number} created by {current_user.full_name}"
    )
    
    return case


@router.get("/{case_id}", response_model=CaseDetailResponse)
async def get_case(
    case_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get case by ID with full details"""
    case = db.query(Case).options(
        joinedload(Case.created_by_user),
        joinedload(Case.assigned_officer),
        joinedload(Case.department)
    ).filter(Case.case_id == case_id).first()
    
    if not case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Case not found"
        )
    
    return case


@router.get("/{case_id}/number/{case_number}", response_model=CaseDetailResponse)
async def get_case_by_number(
    case_number: str,
    case_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get case by case number"""
    case = db.query(Case).options(
        joinedload(Case.created_by_user),
        joinedload(Case.assigned_officer),
        joinedload(Case.department)
    ).filter(
        Case.case_id == case_id,
        Case.case_number == case_number
    ).first()
    
    if not case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Case not found"
        )
    
    return case


@router.put("/{case_id}", response_model=CaseResponse)
async def update_case(
    case_id: int,
    case_data: CaseUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update case details"""
    case = db.query(Case).filter(Case.case_id == case_id).first()
    
    if not case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Case not found"
        )
    
    if case.case_status == CaseStatus.CLOSED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot update closed case"
        )
    
    update_data = case_data.model_dump(exclude_unset=True)
    changes = []
    
    for field, value in update_data.items():
        old_value = getattr(case, field)
        if old_value != value:
            setattr(case, field, value)
            changes.append(f"{field}: {old_value} -> {value}")
    
    db.commit()
    db.refresh(case)
    
    if changes:
        log_timeline(
            db=db,
            case_id=case_id,
            officer_id=current_user.user_id,
            action_type="CASE_UPDATED",
            description=f"Updated: {', '.join(changes)}"
        )
    
    return case


@router.patch("/{case_id}/status", response_model=CaseResponse)
async def update_case_status(
    case_id: int,
    status_data: CaseStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update case status"""
    case = db.query(Case).filter(Case.case_id == case_id).first()
    
    if not case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Case not found"
        )
    
    old_status = case.case_status
    case.case_status = status_data.case_status
    
    if status_data.closure_notes:
        case.closure_notes = status_data.closure_notes
    
    if status_data.case_status == CaseStatus.CLOSED:
        case.closure_date = date.today()
    
    db.commit()
    db.refresh(case)
    
    log_timeline(
        db=db,
        case_id=case_id,
        officer_id=current_user.user_id,
        action_type="STATUS_CHANGED",
        description=f"Status changed from {old_status} to {status_data.case_status}"
    )
    
    return case


@router.patch("/{case_id}/priority", response_model=CaseResponse)
async def update_case_priority(
    case_id: int,
    case_priority: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update case priority"""
    case = db.query(Case).filter(Case.case_id == case_id).first()
    
    if not case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Case not found"
        )
    
    case.case_priority = case_priority
    db.commit()
    db.refresh(case)
    
    log_timeline(
        db=db,
        case_id=case_id,
        officer_id=current_user.user_id,
        action_type="PRIORITY_CHANGED",
        description=f"Priority changed to {case_priority}"
    )
    
    return case


@router.post("/{case_id}/assign", response_model=CaseResponse)
async def assign_case(
    case_id: int,
    assign_data: CaseAssign,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Assign case to an officer"""
    case = db.query(Case).filter(Case.case_id == case_id).first()
    
    if not case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Case not found"
        )
    
    officer = db.query(User).filter(User.user_id == assign_data.assigned_officer_id).first()
    if not officer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Officer not found"
        )
    
    old_officer_id = case.assigned_officer_id
    case.assigned_officer_id = assign_data.assigned_officer_id
    
    if case.case_status == CaseStatus.OPEN:
        case.case_status = CaseStatus.UNDER_INVESTIGATION
    
    db.commit()
    db.refresh(case)
    
    log_timeline(
        db=db,
        case_id=case_id,
        officer_id=current_user.user_id,
        action_type="OFFICER_ASSIGNED",
        description=f"Case assigned to {officer.full_name}" + 
                   (f" (Notes: {assign_data.notes})" if assign_data.notes else "")
    )
    
    return case


@router.post("/{case_id}/close", response_model=CaseResponse)
async def close_case(
    case_id: int,
    close_data: CaseClose,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Close case with verdict"""
    case = db.query(Case).filter(Case.case_id == case_id).first()
    
    if not case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Case not found"
        )
    
    case.case_status = CaseStatus.CLOSED
    case.verdict = close_data.verdict
    case.closure_notes = close_data.closure_notes
    case.closure_date = date.today()
    
    db.commit()
    db.refresh(case)
    
    log_timeline(
        db=db,
        case_id=case_id,
        officer_id=current_user.user_id,
        action_type="CASE_CLOSED",
        description=f"Case closed with verdict: {close_data.verdict}"
    )
    
    return case


@router.delete("/{case_id}", status_code=status.HTTP_204_NO_CONTENT)
async def archive_case(
    case_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "department_head"))
):
    """Archive a case"""
    case = db.query(Case).filter(Case.case_id == case_id).first()
    
    if not case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Case not found"
        )
    
    case.case_status = CaseStatus.ARCHIVED
    db.commit()


# Case Notes endpoints
notes_router = APIRouter(prefix="/cases/{case_id}/notes", tags=["Case Notes"])


@notes_router.get("", response_model=List[CaseNoteResponse])
async def list_case_notes(
    case_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List all notes for a case"""
    return db.query(CaseNote).filter(
        CaseNote.case_id == case_id
    ).order_by(desc(CaseNote.created_at)).all()


@notes_router.post("", response_model=CaseNoteResponse, status_code=status.HTTP_201_CREATED)
async def create_case_note(
    case_id: int,
    note_data: CaseNoteCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Add a note to a case"""
    case = db.query(Case).filter(Case.case_id == case_id).first()
    if not case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Case not found"
        )
    
    note = CaseNote(
        case_id=case_id,
        officer_id=current_user.user_id,
        **note_data.model_dump(exclude={"case_id"})
    )
    
    db.add(note)
    db.commit()
    db.refresh(note)
    
    log_timeline(
        db=db,
        case_id=case_id,
        officer_id=current_user.user_id,
        action_type="NOTE_ADDED",
        description=f"Note added: {note_data.title or 'Untitled'}"
    )
    
    return note


# Case Timeline endpoints
timeline_router = APIRouter(prefix="/cases/{case_id}/timeline", tags=["Case Timeline"])


@timeline_router.get("", response_model=List[CaseTimelineResponse])
async def get_case_timeline(
    case_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get case timeline"""
    return db.query(CaseTimeline).filter(
        CaseTimeline.case_id == case_id
    ).order_by(desc(CaseTimeline.created_at)).all()


# Criminal association endpoints
criminals_router = APIRouter(prefix="/cases/{case_id}/criminals", tags=["Case Criminals"])


@criminals_router.get("", response_model=List[CaseCriminalResponse])
async def list_case_criminals(
    case_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List all criminals associated with a case"""
    return db.query(CaseCriminal).filter(
        CaseCriminal.case_id == case_id
    ).all()


@criminals_router.post("", response_model=CaseCriminalResponse, status_code=status.HTTP_201_CREATED)
async def add_criminal_to_case(
    case_id: int,
    criminal_data: CaseCriminalCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Add a criminal to a case"""
    case = db.query(Case).filter(Case.case_id == case_id).first()
    if not case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Case not found"
        )
    
    existing = db.query(CaseCriminal).filter(
        CaseCriminal.case_id == case_id,
        CaseCriminal.criminal_id == criminal_data.criminal_id
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Criminal already linked to this case"
        )
    
    case_criminal = CaseCriminal(
        case_id=case_id,
        **criminal_data.model_dump()
    )
    
    db.add(case_criminal)
    db.commit()
    db.refresh(case_criminal)
    
    log_timeline(
        db=db,
        case_id=case_id,
        officer_id=current_user.user_id,
        action_type="CRIMINAL_LINKED",
        description=f"Criminal ID {criminal_data.criminal_id} linked as {criminal_data.role_in_case}"
    )
    
    return case_criminal


@criminals_router.delete("/{criminal_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_criminal_from_case(
    case_id: int,
    criminal_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Remove a criminal from a case"""
    case_criminal = db.query(CaseCriminal).filter(
        CaseCriminal.case_id == case_id,
        CaseCriminal.criminal_id == criminal_id
    ).first()
    
    if not case_criminal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Criminal not linked to this case"
        )
    
    db.delete(case_criminal)
    db.commit()
    
    log_timeline(
        db=db,
        case_id=case_id,
        officer_id=current_user.user_id,
        action_type="CRIMINAL_REMOVED",
        description=f"Criminal ID {criminal_id} removed from case"
    )
