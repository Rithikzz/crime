"""
Criminal model for suspect/accused tracking
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Date, Boolean, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from ..db.session import Base
from .user import Gender


class Criminal(Base):
    """Criminal/Suspect profiles"""
    __tablename__ = "criminals"

    criminal_id = Column(Integer, primary_key=True, index=True)
    
    # Basic Information
    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50), nullable=False)
    full_name = Column(String(100))
    date_of_birth = Column(Date)
    gender = Column(String(20))
    nationality = Column(String(50))
    
    # Physical Description
    height_cm = Column(Integer)
    weight_kg = Column(Float)
    build_type = Column(String(30))
    hair_color = Column(String(30))
    eye_color = Column(String(30))
    visible_marks = Column(Text)
    photo_url = Column(String(500))
    
    # Identification Documents
    aadhar_number = Column(String(12), unique=True)
    pan_number = Column(String(10), unique=True)
    passport_number = Column(String(20))
    driving_license = Column(String(20))
    
    # Contact
    phone = Column(String(20))
    email = Column(String(100))
    address = Column(String(255))
    permanent_address = Column(Text)
    
    # Employment
    occupation = Column(String(100))
    employer_name = Column(String(200))
    
    # Criminal History
    criminal_history = Column(Text)
    previous_cases_count = Column(Integer, default=0)
    known_associates = Column(Text)
    is_repeat_offender = Column(Boolean, default=False)
    
    # Status
    status = Column(String(20), default="at_large")
    
    # Biometric
    fingerprint_id = Column(String(50))
    
    # Recording
    recorded_by = Column(Integer, ForeignKey("users.user_id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    recorded_by_officer = relationship("User", back_populates="criminal_records")
    case_associations = relationship("CaseCriminal", back_populates="criminal")

    def __repr__(self) -> str:
        return f"<Criminal {self.full_name}>"


class Evidence(Base):
    """Evidence items"""
    __tablename__ = "evidence"

    evidence_id = Column(Integer, primary_key=True, index=True)
    case_id = Column(Integer, ForeignKey("cases.case_id", ondelete="CASCADE"), nullable=False)
    
    # Identification
    barcode = Column(String(50), unique=True, nullable=False, index=True)
    evidence_number = Column(String(50))
    description = Column(String(255), nullable=False)
    evidence_type = Column(String(50), nullable=False)
    
    # Location Found
    location_found = Column(String(255))
    latitude = Column(String(20))
    longitude = Column(String(20))
    
    # Collection Details
    collected_date = Column(Date)
    collected_by = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    collection_method = Column(String(100))
    
    # Storage
    status = Column(String(50), default="collected")
    storage_location = Column(String(100))
    storage_shelf = Column(String(50))
    
    # Chain of Custody
    current_custodian = Column(Integer, ForeignKey("users.user_id"))
    last_custody_transfer = Column(DateTime(timezone=True))
    
    # Analysis
    lab_results = Column(Text)
    analysis_date = Column(Date)
    
    # Photos
    photos_urls = Column(Text)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    case_ = relationship("Case", back_populates="evidence")


class EvidenceCustody(Base):
    """Evidence chain of custody log"""
    __tablename__ = "evidence_custody"

    custody_id = Column(Integer, primary_key=True, index=True)
    evidence_id = Column(Integer, ForeignKey("evidence.evidence_id", ondelete="CASCADE"), nullable=False)
    custodian_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    custody_action = Column(String(50), nullable=False)
    from_location = Column(String(100))
    to_location = Column(String(100))
    notes = Column(Text)
    received_at = Column(DateTime(timezone=True), server_default=func.now())

    evidence = relationship("Evidence")
