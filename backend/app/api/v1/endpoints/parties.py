from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from ...db.session import get_db
from ...models.user import User
from ...models.models import Victim, Witness, CaseNote, Document
from ...schemas.party import (
    VictimCreate, VictimUpdate, VictimResponse,
    WitnessCreate, WitnessUpdate, WitnessResponse,
    CaseNoteCreate, CaseNoteUpdate, CaseNoteResponse,
    DocumentCreate, DocumentResponse
)
from ...schemas.common import ApiResponse
from ...core.deps import get_current_user

router = APIRouter(prefix="/cases", tags=["Case Parties"])


# Victim endpoints
victims_router = APIRouter(prefix="/victims", tags=["Victims"])


@victims_router.get("", response_model=List[VictimResponse])
async def list_victims(
    case_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Victim)
    if case_id:
        query = query.filter(Victim.case_id == case_id)
    return query.all()


@victims_router.post("", response_model=VictimResponse)
async def create_victim(
    victim_data: VictimCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    victim = Victim(**victim_data.model_dump())
    db.add(victim)
    db.commit()
    db.refresh(victim)
    return victim


@victims_router.get("/{victim_id}", response_model=VictimResponse)
async def get_victim(
    victim_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    victim = db.query(Victim).filter(Victim.victim_id == victim_id).first()
    if not victim:
        raise HTTPException(status_code=404, detail="Victim not found")
    return victim


@victims_router.put("/{victim_id}", response_model=VictimResponse)
async def update_victim(
    victim_id: int,
    victim_data: VictimUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    victim = db.query(Victim).filter(Victim.victim_id == victim_id).first()
    if not victim:
        raise HTTPException(status_code=404, detail="Victim not found")
    
    for key, value in victim_data.model_dump(exclude_unset=True).items():
        setattr(victim, key, value)
    
    db.commit()
    db.refresh(victim)
    return victim


@victims_router.delete("/{victim_id}", response_model=ApiResponse)
async def delete_victim(
    victim_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    victim = db.query(Victim).filter(Victim.victim_id == victim_id).first()
    if not victim:
        raise HTTPException(status_code=404, detail="Victim not found")
    
    db.delete(victim)
    db.commit()
    
    return ApiResponse(message="Victim deleted successfully")


# Witness endpoints
witnesses_router = APIRouter(prefix="/witnesses", tags=["Witnesses"])


@witnesses_router.get("", response_model=List[WitnessResponse])
async def list_witnesses(
    case_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Witness)
    if case_id:
        query = query.filter(Witness.case_id == case_id)
    return query.all()


@witnesses_router.post("", response_model=WitnessResponse)
async def create_witness(
    witness_data: WitnessCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    witness = Witness(**witness_data.model_dump())
    db.add(witness)
    db.commit()
    db.refresh(witness)
    return witness


@witnesses_router.get("/{witness_id}", response_model=WitnessResponse)
async def get_witness(
    witness_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    witness = db.query(Witness).filter(Witness.witness_id == witness_id).first()
    if not witness:
        raise HTTPException(status_code=404, detail="Witness not found")
    return witness


@witnesses_router.put("/{witness_id}", response_model=WitnessResponse)
async def update_witness(
    witness_id: int,
    witness_data: WitnessUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    witness = db.query(Witness).filter(Witness.witness_id == witness_id).first()
    if not witness:
        raise HTTPException(status_code=404, detail="Witness not found")
    
    for key, value in witness_data.model_dump(exclude_unset=True).items():
        setattr(witness, key, value)
    
    db.commit()
    db.refresh(witness)
    return witness


@witnesses_router.delete("/{witness_id}", response_model=ApiResponse)
async def delete_witness(
    witness_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    witness = db.query(Witness).filter(Witness.witness_id == witness_id).first()
    if not witness:
        raise HTTPException(status_code=404, detail="Witness not found")
    
    db.delete(witness)
    db.commit()
    
    return ApiResponse(message="Witness deleted successfully")


# Case Notes endpoints
notes_router = APIRouter(prefix="/notes", tags=["Case Notes"])


@notes_router.get("", response_model=List[CaseNoteResponse])
async def list_notes(
    case_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    notes = db.query(CaseNote).filter(CaseNote.case_id == case_id).order_by(CaseNote.created_at.desc()).all()
    return notes


@notes_router.post("", response_model=CaseNoteResponse)
async def create_note(
    note_data: CaseNoteCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    note = CaseNote(
        officer_id=current_user.user_id,
        **note_data.model_dump()
    )
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


@notes_router.get("/{note_id}", response_model=CaseNoteResponse)
async def get_note(
    note_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    note = db.query(CaseNote).filter(CaseNote.note_id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    return note


@notes_router.put("/{note_id}", response_model=CaseNoteResponse)
async def update_note(
    note_id: int,
    note_data: CaseNoteUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    note = db.query(CaseNote).filter(CaseNote.note_id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    
    if note.officer_id != current_user.user_id:
        raise HTTPException(status_code=403, detail="Not authorized to edit this note")
    
    for key, value in note_data.model_dump(exclude_unset=True).items():
        setattr(note, key, value)
    
    db.commit()
    db.refresh(note)
    return note


@notes_router.delete("/{note_id}", response_model=ApiResponse)
async def delete_note(
    note_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    note = db.query(CaseNote).filter(CaseNote.note_id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    
    if note.officer_id != current_user.user_id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this note")
    
    db.delete(note)
    db.commit()
    
    return ApiResponse(message="Note deleted successfully")


# Documents endpoints
documents_router = APIRouter(prefix="/documents", tags=["Documents"])


@documents_router.get("", response_model=List[DocumentResponse])
async def list_documents(
    case_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Document)
    if case_id:
        query = query.filter(Document.case_id == case_id)
    return query.order_by(Document.created_at.desc()).all()


@documents_router.post("", response_model=DocumentResponse)
async def create_document(
    document_data: DocumentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    document = Document(
        uploaded_by=current_user.user_id,
        **document_data.model_dump()
    )
    db.add(document)
    db.commit()
    db.refresh(document)
    return document


@documents_router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    document = db.query(Document).filter(Document.document_id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    return document


@documents_router.delete("/{document_id}", response_model=ApiResponse)
async def delete_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    document = db.query(Document).filter(Document.document_id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    db.delete(document)
    db.commit()
    
    return ApiResponse(message="Document deleted successfully")
