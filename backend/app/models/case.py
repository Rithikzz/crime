"""
Case model for criminal cases
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Date, Time, Enum as SQLEnum, Boolean, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum

from ..db.session import Base
from .user import CaseStatus, CasePriority


class Case(Base):
    """Criminal case records"""
    __tablename__ = "cases"

    case_id = Column(Integer, primary_key=True, index=True)
    case_number = Column(String(50), unique=True, nullable=False, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    
    # Classification
    case_type = Column(String(50), nullable=False)
    case_status = Column(SQLEnum(CaseStatus), default=CaseStatus.OPEN)
    case_priority = Column(SQLEnum(CasePriority), default=CasePriority.MEDIUM)
    
    # FIR Reference
    fir_number = Column(String(50), ForeignKey("fir.fir_number"))
    fir_date = Column(Date)
    
    # Location
    incident_location = Column(String(255))
    city = Column(String(100))
    district = Column(String(100))
    latitude = Column(Float)
    longitude = Column(Float)
    incident_date = Column(Date)
    incident_time = Column(Time)
    
    # Assignment
    created_by = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    assigned_officer_id = Column(Integer, ForeignKey("users.user_id"))
    department_id = Column(Integer, ForeignKey("departments.department_id"))
    
    # Court Information
    court_name = Column(String(255))
    court_case_number = Column(String(50))
    judge_name = Column(String(100))
    hearing_date = Column(Date)
    
    # Resolution
    verdict = Column(Text)
    closure_date = Column(Date)
    closure_notes = Column(Text)
    
    # Metadata
    is_linked_to_fir = Column(Boolean, default=True)
    linked_cases = Column(String(500))
    case_closed_reason = Column(String(100))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    fir = relationship(
        "FIR",
        back_populates="case",
        uselist=False,
        foreign_keys="FIR.case_id",
        primaryjoin="Case.case_id == FIR.case_id",
    )
    created_by_user = relationship("User", back_populates="cases_created", foreign_keys=[created_by])
    assigned_officer = relationship("User", back_populates="cases_assigned", foreign_keys=[assigned_officer_id])
    department = relationship("Department", back_populates="cases")
    criminals = relationship("CaseCriminal", back_populates="case_", cascade="all, delete-orphan")
    evidence = relationship("Evidence", back_populates="case_", cascade="all, delete-orphan")
    case_notes = relationship("CaseNote", back_populates="case_", cascade="all, delete-orphan")
    documents = relationship("CaseDocument", back_populates="case_", cascade="all, delete-orphan")
    timeline = relationship("CaseTimeline", back_populates="case_", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Case {self.case_number}>"


class CaseCriminal(Base):
    """Association table for cases and criminals"""
    __tablename__ = "case_criminals"

    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(Integer, ForeignKey("cases.case_id", ondelete="CASCADE"), nullable=False)
    criminal_id = Column(Integer, ForeignKey("criminals.criminal_id", ondelete="RESTRICT"), nullable=False)
    role_in_case = Column(String(50), default="accused")
    is_primary = Column(Boolean, default=False)
    arrest_date = Column(Date)
    bail_status = Column(String(50))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    case_ = relationship("Case", back_populates="criminals")
    criminal = relationship("Criminal", back_populates="case_associations")


class CaseNote(Base):
    """Investigation notes"""
    __tablename__ = "case_notes"

    note_id = Column(Integer, primary_key=True, index=True)
    case_id = Column(Integer, ForeignKey("cases.case_id", ondelete="CASCADE"), nullable=False)
    officer_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    title = Column(String(200))
    content = Column(Text, nullable=False)
    note_type = Column(String(50), default="general")
    is_confidential = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    case_ = relationship("Case", back_populates="case_notes")


class CaseDocument(Base):
    """Case documents"""
    __tablename__ = "case_documents"

    document_id = Column(Integer, primary_key=True, index=True)
    case_id = Column(Integer, ForeignKey("cases.case_id", ondelete="CASCADE"), nullable=False)
    uploaded_by = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    document_type = Column(String(50))
    title = Column(String(200))
    file_name = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer)
    mime_type = Column(String(100))
    description = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    case_ = relationship("Case", back_populates="documents")


class CaseTimeline(Base):
    """Case timeline events"""
    __tablename__ = "case_timeline"

    timeline_id = Column(Integer, primary_key=True, index=True)
    case_id = Column(Integer, ForeignKey("cases.case_id", ondelete="CASCADE"), nullable=False)
    officer_id = Column(Integer, ForeignKey("users.user_id"))
    action_type = Column(String(50), nullable=False)
    description = Column(Text)
    entity_type = Column(String(50))
    entity_id = Column(Integer)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    case_ = relationship("Case", back_populates="timeline")
