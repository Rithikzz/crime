"""
API v1 router - combines all endpoints
"""

from fastapi import APIRouter

from .endpoints.auth import router as auth_router
from .endpoints.users import router as users_router, roles_router, departments_router
from .endpoints.fir import router as fir_router
from .endpoints.cases import router as cases_router, notes_router, timeline_router, criminals_router as case_criminals_router
from .endpoints.criminals import router as criminal_list_router, evidence_router
from .endpoints.dashboard import router as dashboard_router

api_router = APIRouter()

api_router.include_router(auth_router)
api_router.include_router(users_router)
api_router.include_router(roles_router)
api_router.include_router(departments_router)
api_router.include_router(fir_router)
api_router.include_router(cases_router)
api_router.include_router(notes_router)
api_router.include_router(timeline_router)
api_router.include_router(case_criminals_router)
api_router.include_router(criminal_list_router)
api_router.include_router(evidence_router)
api_router.include_router(dashboard_router)
