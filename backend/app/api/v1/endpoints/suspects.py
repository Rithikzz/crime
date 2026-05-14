from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy.orm import joinedload
from typing import List, Optional

from ...db.session import get_db
from ...models.user import User
from ...models.models import Suspect, CaseSuspect, Case
from ...schemas.suspect import (
    SuspectCreate, SuspectUpdate, SuspectResponse,
    CaseSuspectCreate, CaseSuspectResponse
)
from ...schemas.common import ApiResponse
from ...core.deps import get_current_user

router = APIRouter(prefix="/suspects", tags=["Suspects"])


@router.get("", response_model=List[SuspectResponse])
async def list_suspects(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Suspect)
    
    if search:
        query = query.filter(
            (Suspect.first_name.ilike(f"%{search}%")) |
            (Suspect.last_name.ilike(f"%{search}%")) |
            (Suspect.phone.ilike(f"%{search}%"))
        )
    
    suspects = query.order_by(Suspect.created_at.desc()).offset((page - 1) * per_page).limit(per_page).all()
    
    return suspects


@router.post("", response_model=SuspectResponse)
async def create_suspect(
    suspect_data: SuspectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    suspect = Suspect(**suspect_data.model_dump())
    db.add(suspect)
    db.commit()
    db.refresh(suspect)
    
    return suspect


@router.get("/{suspect_id}", response_model=SuspectResponse)
async def get_suspect(
    suspect_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    suspect = db.query(Suspect).filter(Suspect.suspect_id == suspect_id).first()
    if not suspect:
        raise HTTPException(status_code=404, detail="Suspect not found")
    
    return suspect


@router.put("/{suspect_id}", response_model=SuspectResponse)
async def update_suspect(
    suspect_id: int,
    suspect_data: SuspectUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    suspect = db.query(Suspect).filter(Suspect.suspect_id == suspect_id).first()
    if not suspect:
        raise HTTPException(status_code=404, detail="Suspect not found")
    
    for key, value in suspect_data.model_dump(exclude_unset=True).items():
        setattr(suspect, key, value)
    
    db.commit()
    db.refresh(suspect)
    
    return suspect


@router.get("/{suspect_id}/cases", response_model=List[CaseSuspectResponse])
async def get_suspect_cases(
    suspect_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    suspect = db.query(Suspect).filter(Suspect.suspect_id == suspect_id).first()
    if not suspect:
        raise HTTPException(status_code=404, detail="Suspect not found")
    
    case_suspects = db.query(CaseSuspect).options(
        joinedload(CaseSuspect.suspect)
    ).filter(CaseSuspect.suspect_id == suspect_id).all()
    
    return case_suspects


@router.get("/{suspect_id}/history", response_model=List)
async def get_suspect_criminal_history(
    suspect_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    suspect = db.query(Suspect).filter(Suspect.suspect_id == suspect_id).first()
    if not suspect:
        raise HTTPException(status_code=404, detail="Suspect not found")
    
    case_suspects = db.query(CaseSuspect).filter(
        CaseSuspect.suspect_id == suspect_id
    ).all()
    
    history = []
    for cs in case_suspects:
        case = db.query(Case).filter(Case.case_id == cs.case_id).first()
        if case:
            history.append({
                "case_number": case.case_number,
                "case_type": case.case_type,
                "case_status": case.case_status,
                "verdict": case.verdict,
                "closure_date": case.closure_date,
                "role_in_case": cs.role_in_case
            })
    
    return history


# Case Suspect endpoints
case_suspect_router = APIRouter(prefix="/case-suspects", tags=["Case Suspects"])


@case_suspect_router.post("", response_model=CaseSuspectResponse)
async def add_suspect_to_case(
    case_suspect_data: CaseSuspectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    case = db.query(Case).filter(Case.case_id == case_suspect_data.case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    suspect = db.query(Suspect).filter(Suspect.suspect_id == case_suspect_data.suspect_id).first()
    if not suspect:
        raise HTTPException(status_code=404, detail="Suspect not found")
    
    existing = db.query(CaseSuspect).filter(
        CaseSuspect.case_id == case_suspect_data.case_id,
        CaseSuspect.suspect_id == case_suspect_data.suspect_id
    ).first()
    
    if existing:
        raise HTTPException(status_code=400, detail="Suspect already linked to this case")
    
    case_suspect = CaseSuspect(**case_suspect_data.model_dump())
    db.add(case_suspect)
    db.commit()
    db.refresh(case_suspect)
    
    return case_suspect


@case_suspect_router.delete("/{id}", response_model=ApiResponse)
async def remove_suspect_from_case(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    case_suspect = db.query(CaseSuspect).filter(CaseSuspect.id == id).first()
    if not case_suspect:
        raise HTTPException(status_code=404, detail="Case suspect record not found")
    
    db.delete(case_suspect)
    db.commit()
    
    return ApiResponse(message="Suspect removed from case successfully")
