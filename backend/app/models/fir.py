"""
FIR (First Information Report) model
"""

from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, Date, Time, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum

from ..db.session import Base


class IncidentType(str, enum.Enum):
    THEFT = "theft"
    ASSAULT = "assault"
    ROBBERY = "robbery"
    BURGLARY = "burglary"
    FRAUD = "fraud"
    CYBERCRIME = "cybercrime"
    HOMICIDE = "homicide"
    KIDNAPPING = "kidnapping"
    VANDALISM = "vandalism"
    DRUG_OFFENSE = "drug_offense"
    SEXUAL_OFFENSE = "sexual_offense"
    OTHER = "other"


class FIRStatus(str, enum.Enum):
    PENDING = "pending"
    VERIFIED = "verified"
    ASSIGNED = "assigned"
    CLOSED = "closed"


class FIR(Base):
    """First Information Report - Initial crime report"""
    __tablename__ = "fir"

    fir_id = Column(Integer, primary_key=True, index=True)
    fir_number = Column(String(50), unique=True, nullable=False, index=True)
    
    # Incident Details
    incident_type = Column(SQLEnum(IncidentType), nullable=False)
    incident_date = Column(Date, nullable=False)
    incident_time = Column(Time)
    incident_description = Column(Text, nullable=False)
    
    # Location
    incident_location = Column(String(255), nullable=False)
    city = Column(String(100))
    district = Column(String(100))
    pincode = Column(String(10))
    latitude = Column(String(20))
    longitude = Column(String(20))
    
    # Reporter Information
    reporter_name = Column(String(100), nullable=False)
    reporter_phone = Column(String(20))
    reporter_email = Column(String(100))
    reporter_address = Column(String(255))
    reporter_relationship = Column(String(50))
    
    # Reporting
    reported_by = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    reporting_station = Column(String(100))
    
    # Status
    status = Column(SQLEnum(FIRStatus), default=FIRStatus.PENDING)
    is_verified = Column(Boolean, default=False)
    verified_by = Column(Integer, ForeignKey("users.user_id"))
    verified_at = Column(DateTime(timezone=True))
    verification_notes = Column(Text)
    
    # Linked Case
    case_id = Column(Integer, ForeignKey("cases.case_id"))
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    reporting_officer = relationship("User", back_populates="fir_reports", foreign_keys=[reported_by])
    case = relationship(
        "Case",
        back_populates="fir",
        uselist=False,
        foreign_keys=[case_id],
        primaryjoin="FIR.case_id == Case.case_id",
    )

    def __repr__(self) -> str:
        return f"<FIR {self.fir_number}>"
