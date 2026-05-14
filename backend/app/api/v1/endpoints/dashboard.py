"""
Dashboard and analytics endpoints
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from datetime import datetime, timedelta

from ....db.session import get_db
from ....core.security import get_current_user
from ....models.user import User
from ....models.fir import FIR, FIRStatus
from ....models.case import Case, CaseStatus
from ....models.criminal import Criminal
from ....models.criminal import Evidence
from ....schemas.common import DashboardStats, ApiResponse, PaginatedResponse, PaginationMeta

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/stats", response_model=DashboardStats)
async def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get dashboard statistics"""
    total_cases = db.query(Case).count()
    open_cases = db.query(Case).filter(Case.case_status == CaseStatus.OPEN).count()
    under_investigation = db.query(Case).filter(
        Case.case_status == CaseStatus.UNDER_INVESTIGATION
    ).count()
    awaiting_trial = db.query(Case).filter(
        Case.case_status == CaseStatus.AWAITING_TRIAL
    ).count()
    closed_cases = db.query(Case).filter(Case.case_status == CaseStatus.CLOSED).count()
    
    total_firs = db.query(FIR).count()
    pending_firs = db.query(FIR).filter(
        FIR.status.in_([FIRStatus.PENDING, FIRStatus.VERIFIED])
    ).count()
    
    total_criminals = db.query(Criminal).count()
    repeat_offenders = db.query(Criminal).filter(
        Criminal.is_repeat_offender == True
    ).count()
    
    total_evidence = db.query(Evidence).count()
    pending_evidence = db.query(Evidence).filter(
        Evidence.status.in_(["collected", "in_storage"])
    ).count()
    
    return DashboardStats(
        total_cases=total_cases,
        open_cases=open_cases,
        under_investigation_cases=under_investigation,
        awaiting_trial_cases=awaiting_trial,
        closed_cases=closed_cases,
        total_firs=total_firs,
        pending_firs=pending_firs,
        total_criminals=total_criminals,
        repeat_offenders=repeat_offenders,
        total_evidence=total_evidence,
        pending_evidence=pending_evidence
    )


@router.get("/recent-cases", response_model=PaginatedResponse)
async def get_recent_cases(
    limit: int = Query(5, ge=1, le=20),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get recently updated cases"""
    from ....schemas.case import CaseListResponse
    
    cases = db.query(Case).order_by(
        Case.updated_at.desc()
    ).limit(limit).all()
    
    return PaginatedResponse(
        data=[CaseListResponse.model_validate(c) for c in cases],
        meta=PaginationMeta(
            page=1,
            per_page=limit,
            total=len(cases),
            total_pages=1
        ),
        message="Recent cases retrieved successfully"
    )


@router.get("/recent-firs", response_model=PaginatedResponse)
async def get_recent_firs(
    limit: int = Query(5, ge=1, le=20),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get recently filed FIRs"""
    from ....schemas.fir import FIRListResponse
    
    firs = db.query(FIR).order_by(
        FIR.created_at.desc()
    ).limit(limit).all()
    
    return PaginatedResponse(
        data=[FIRListResponse.model_validate(f) for f in firs],
        meta=PaginationMeta(
            page=1,
            per_page=limit,
            total=len(firs),
            total_pages=1
        ),
        message="Recent FIRs retrieved successfully"
    )


@router.get("/crime-by-type", response_model=list)
async def get_crime_by_type(
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get crime statistics by type"""
    query = db.query(
        Case.case_type,
        func.count(Case.case_id).label('count')
    ).group_by(Case.case_type)
    
    results = query.all()
    total = sum(r.count for r in results)
    
    return [
        {
            "case_type": r.case_type,
            "count": r.count,
            "percentage": round((r.count / total * 100) if total > 0 else 0, 2)
        }
        for r in results
    ]


@router.get("/case-status-distribution", response_model=list)
async def get_case_status_distribution(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get case status distribution"""
    results = db.query(
        Case.case_status,
        func.count(Case.case_id).label('count')
    ).group_by(Case.case_status).all()
    
    total = sum(r.count for r in results)
    
    return [
        {
            "status": r.case_status.value if r.case_status else r.case_status,
            "count": r.count,
            "percentage": round((r.count / total * 100) if total > 0 else 0, 2)
        }
        for r in results
    ]


@router.get("/clearance-rate", response_model=dict)
async def get_clearance_rate(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get case clearance rate"""
    total = db.query(Case).count()
    closed = db.query(Case).filter(Case.case_status == CaseStatus.CLOSED).count()
    
    rate = round((closed / total * 100) if total > 0 else 0, 2)
    
    return {
        "total_cases": total,
        "closed_cases": closed,
        "clearance_rate": rate
    }


@router.get("/monthly-trends", response_model=list)
async def get_monthly_trends(
    months: int = Query(6, ge=1, le=12),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get monthly case trends"""
    trends = []
    today = datetime.now()
    
    for i in range(months):
        month_start = (today - timedelta(days=30 * i)).replace(day=1)
        if i > 0:
            month_end = (month_start + timedelta(days=32)).replace(day=1)
        else:
            month_end = today
        
        cases_count = db.query(Case).filter(
            Case.created_at >= month_start,
            Case.created_at < month_end
        ).count()
        
        firs_count = db.query(FIR).filter(
            FIR.created_at >= month_start,
            FIR.created_at < month_end
        ).count()
        
        trends.append({
            "month": month_start.strftime("%Y-%m"),
            "cases": cases_count,
            "firs": firs_count
        })
    
    return list(reversed(trends))
