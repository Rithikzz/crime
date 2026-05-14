from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
import random
import string

from ...db.session import get_db
from ...models.user import User
from ...models.models import Evidence, EvidenceCustodyLog
from ...schemas.evidence import (
    EvidenceCreate, EvidenceUpdate, EvidenceResponse,
    EvidenceStatusUpdate, EvidenceTransfer, EvidenceCustodyLogResponse
)
from ...schemas.common import ApiResponse
from ...core.deps import get_current_user

router = APIRouter(prefix="/evidence", tags=["Evidence"])


def generate_barcode() -> str:
    chars = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
    return f"EVD-{chars}"


@router.get("", response_model=List[EvidenceResponse])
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
    query = db.query(Evidence)
    
    if case_id:
        query = query.filter(Evidence.case_id == case_id)
    
    if status:
        query = query.filter(Evidence.status == status)
    
    if evidence_type:
        query = query.filter(Evidence.evidence_type == evidence_type)
    
    if search:
        query = query.filter(
            (Evidence.barcode.ilike(f"%{search}%")) |
            (Evidence.description.ilike(f"%{search}%"))
        )
    
    evidence = query.order_by(Evidence.created_at.desc()).offset((page - 1) * per_page).limit(per_page).all()
    
    return evidence


@router.post("", response_model=EvidenceResponse)
async def create_evidence(
    evidence_data: EvidenceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    barcode = generate_barcode()
    
    evidence = Evidence(
        barcode=barcode,
        collected_by=current_user.user_id,
        **evidence_data.model_dump()
    )
    db.add(evidence)
    db.commit()
    db.refresh(evidence)
    
    custody_log = EvidenceCustodyLog(
        evidence_id=evidence.evidence_id,
        custodian_id=current_user.user_id,
        custody_action="collected",
        from_location=evidence_data.location_found,
        to_location=evidence.storage_location or "Evidence Room"
    )
    db.add(custody_log)
    db.commit()
    
    return evidence


@router.get("/{evidence_id}", response_model=EvidenceResponse)
async def get_evidence(
    evidence_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    evidence = db.query(Evidence).filter(Evidence.evidence_id == evidence_id).first()
    if not evidence:
        raise HTTPException(status_code=404, detail="Evidence not found")
    
    return evidence


@router.put("/{evidence_id}", response_model=EvidenceResponse)
async def update_evidence(
    evidence_id: int,
    evidence_data: EvidenceUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    evidence = db.query(Evidence).filter(Evidence.evidence_id == evidence_id).first()
    if not evidence:
        raise HTTPException(status_code=404, detail="Evidence not found")
    
    for key, value in evidence_data.model_dump(exclude_unset=True).items():
        setattr(evidence, key, value)
    
    db.commit()
    db.refresh(evidence)
    
    return evidence


@router.patch("/{evidence_id}/status", response_model=EvidenceResponse)
async def update_evidence_status(
    evidence_id: int,
    status_data: EvidenceStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    evidence = db.query(Evidence).filter(Evidence.evidence_id == evidence_id).first()
    if not evidence:
        raise HTTPException(status_code=404, detail="Evidence not found")
    
    old_status = evidence.status
    evidence.status = status_data.status
    
    custody_log = EvidenceCustodyLog(
        evidence_id=evidence_id,
        custodian_id=current_user.user_id,
        custody_action=f"status_change: {old_status} -> {status_data.status}",
        notes=status_data.notes
    )
    db.add(custody_log)
    db.commit()
    db.refresh(evidence)
    
    return evidence


@router.post("/{evidence_id}/transfer", response_model=EvidenceCustodyLogResponse)
async def transfer_evidence(
    evidence_id: int,
    transfer_data: EvidenceTransfer,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    evidence = db.query(Evidence).filter(Evidence.evidence_id == evidence_id).first()
    if not evidence:
        raise HTTPException(status_code=404, detail="Evidence not found")
    
    custody_log = EvidenceCustodyLog(
        evidence_id=evidence_id,
        custodian_id=current_user.user_id,
        custody_action="transfer",
        from_location=evidence.storage_location,
        to_location=transfer_data.to_location,
        notes=transfer_data.notes
    )
    
    evidence.storage_location = transfer_data.to_location
    
    db.add(custody_log)
    db.commit()
    db.refresh(custody_log)
    
    return custody_log


@router.get("/{evidence_id}/custody", response_model=List[EvidenceCustodyLogResponse])
async def get_custody_chain(
    evidence_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    evidence = db.query(Evidence).filter(Evidence.evidence_id == evidence_id).first()
    if not evidence:
        raise HTTPException(status_code=404, detail="Evidence not found")
    
    logs = db.query(EvidenceCustodyLog).filter(
        EvidenceCustodyLog.evidence_id == evidence_id
    ).order_by(EvidenceCustodyLog.timestamp).all()
    
    return logs


@router.get("/barcode/{barcode}", response_model=EvidenceResponse)
async def get_evidence_by_barcode(
    barcode: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    evidence = db.query(Evidence).filter(Evidence.barcode == barcode).first()
    if not evidence:
        raise HTTPException(status_code=404, detail="Evidence not found")
    
    return evidence


@router.post("/{evidence_id}/lab-submit", response_model=EvidenceResponse)
async def submit_to_lab(
    evidence_id: int,
    lab_location: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    evidence = db.query(Evidence).filter(Evidence.evidence_id == evidence_id).first()
    if not evidence:
        raise HTTPException(status_code=404, detail="Evidence not found")
    
    evidence.status = "sent_for_analysis"
    
    custody_log = EvidenceCustodyLog(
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


@router.post("/{evidence_id}/lab-result", response_model=EvidenceResponse)
async def add_lab_result(
    evidence_id: int,
    lab_results: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    evidence = db.query(Evidence).filter(Evidence.evidence_id == evidence_id).first()
    if not evidence:
        raise HTTPException(status_code=404, detail="Evidence not found")
    
    evidence.lab_results = lab_results
    evidence.status = "analyzed"
    db.commit()
    db.refresh(evidence)
    
    return evidence
