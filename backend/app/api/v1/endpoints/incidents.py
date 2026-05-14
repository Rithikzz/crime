from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from ...db.session import get_db
from ...models.user import User
from ...models.models import Incident
from ...schemas.incident import IncidentCreate, IncidentUpdate, IncidentResponse
from ...schemas.common import ApiResponse
from ...core.deps import get_current_user

router = APIRouter(prefix="/incidents", tags=["Incidents"])


@router.get("", response_model=List[IncidentResponse])
async def list_incidents(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    incident_type: Optional[str] = None,
    is_verified: Optional[bool] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Incident)
    
    if incident_type:
        query = query.filter(Incident.incident_type == incident_type)
    
    if is_verified is not None:
        query = query.filter(Incident.is_verified == is_verified)
    
    if search:
        query = query.filter(
            (Incident.description.ilike(f"%{search}%")) |
            (Incident.location_text.ilike(f"%{search}%")) |
            (Incident.reported_by.ilike(f"%{search}%"))
        )
    
    incidents = query.order_by(Incident.created_at.desc()).offset((page - 1) * per_page).limit(per_page).all()
    
    return incidents


@router.post("", response_model=IncidentResponse)
async def create_incident(
    incident_data: IncidentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    incident = Incident(**incident_data.model_dump())
    db.add(incident)
    db.commit()
    db.refresh(incident)
    
    return incident


@router.get("/{incident_id}", response_model=IncidentResponse)
async def get_incident(
    incident_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    incident = db.query(Incident).filter(Incident.incident_id == incident_id).first()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    
    return incident


@router.put("/{incident_id}", response_model=IncidentResponse)
async def update_incident(
    incident_id: int,
    incident_data: IncidentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    incident = db.query(Incident).filter(Incident.incident_id == incident_id).first()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    
    for key, value in incident_data.model_dump(exclude_unset=True).items():
        setattr(incident, key, value)
    
    db.commit()
    db.refresh(incident)
    
    return incident


@router.patch("/{incident_id}/verify", response_model=IncidentResponse)
async def verify_incident(
    incident_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    incident = db.query(Incident).filter(Incident.incident_id == incident_id).first()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    
    incident.is_verified = True
    db.commit()
    db.refresh(incident)
    
    return incident


@router.get("/nearby/locations", response_model=List[IncidentResponse])
async def get_nearby_incidents(
    latitude: float,
    longitude: float,
    radius_km: float = 5.0,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    incidents = db.query(Incident).filter(
        Incident.latitude.isnot(None),
        Incident.longitude.isnot(None)
    ).all()
    
    nearby = []
    for incident in incidents:
        if incident.latitude and incident.longitude:
            try:
                lat_diff = abs(float(incident.latitude) - latitude)
                lng_diff = abs(float(incident.longitude) - longitude)
                if lat_diff < radius_km / 111 and lng_diff < radius_km / (111 * 0.7):
                    nearby.append(incident)
            except (ValueError, TypeError):
                continue
    
    return nearby
