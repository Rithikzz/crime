from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey, Text, Enum as SQLEnum, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..db.session import Base
import enum


class CaseStatus(str, enum.Enum):
    OPEN = "open"
    UNDER_INVESTIGATION = "under_investigation"
    AWAITING_TRIAL = "awaiting_trial"
    CLOSED = "closed"
    ARCHIVED = "archived"


class CasePriority(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class EvidenceStatus(str, enum.Enum):
    COLLECTED = "collected"
    IN_STORAGE = "in_storage"
    SENT_FOR_ANALYSIS = "sent_for_analysis"
    ANALYZED = "analyzed"
    RETURNED = "returned"
    DISPOSED = "disposed"
    MISSING = "missing"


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


class User(Base):
    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50), nullable=False)
    phone = Column(String(20))
    badge_number = Column(String(20), unique=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    role_id = Column(Integer, ForeignKey("roles.role_id"), nullable=False)
    department_id = Column(Integer, ForeignKey("departments.department_id"))

    role = relationship("Role", back_populates="users")
    department = relationship("Department", back_populates="users")
    reported_cases = relationship("Case", back_populates="reporting_officer", foreign_keys="Case.reporting_officer_id")
    assigned_cases = relationship("Case", back_populates="assigned_officer", foreign_keys="Case.assigned_officer_id")
    audit_logs = relationship("AuditLog", back_populates="user")
    notifications = relationship("Notification", back_populates="user")


class Role(Base):
    __tablename__ = "roles"

    role_id = Column(Integer, primary_key=True, index=True)
    role_name = Column(String(50), unique=True, nullable=False)
    description = Column(Text)
    permissions = Column(JSON, default=list)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    users = relationship("User", back_populates="role")


class Department(Base):
    __tablename__ = "departments"

    department_id = Column(Integer, primary_key=True, index=True)
    department_name = Column(String(100), nullable=False)
    location = Column(String(255))
    contact_number = Column(String(20))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    users = relationship("User", back_populates="department")
    cases = relationship("Case", back_populates="department")


class Case(Base):
    __tablename__ = "cases"

    case_id = Column(Integer, primary_key=True, index=True)
    case_number = Column(String(50), unique=True, nullable=False, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    case_type = Column(String(50), nullable=False)
    case_status = Column(SQLEnum(CaseStatus), default=CaseStatus.OPEN)
    case_priority = Column(SQLEnum(CasePriority), default=CasePriority.MEDIUM)
    fir_number = Column(String(50))
    fir_date = Column(String(20))
    court_name = Column(String(255))
    judge_name = Column(String(100))
    verdict = Column(Text)
    closure_date = Column(String(20))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    reporting_officer_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    assigned_officer_id = Column(Integer, ForeignKey("users.user_id"))
    department_id = Column(Integer, ForeignKey("departments.department_id"))

    reporting_officer = relationship("User", back_populates="reported_cases", foreign_keys=[reporting_officer_id])
    assigned_officer = relationship("User", back_populates="assigned_cases", foreign_keys=[assigned_officer_id])
    department = relationship("Department", back_populates="cases")
    incidents = relationship("Incident", back_populates="case", cascade="all, delete-orphan")
    suspects = relationship("CaseSuspect", back_populates="case", cascade="all, delete-orphan")
    evidence = relationship("Evidence", back_populates="case", cascade="all, delete-orphan")
    victims = relationship("Victim", back_populates="case", cascade="all, delete-orphan")
    witnesses = relationship("Witness", back_populates="case", cascade="all, delete-orphan")
    notes = relationship("CaseNote", back_populates="case", cascade="all, delete-orphan")
    documents = relationship("Document", back_populates="case", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="case")


class Incident(Base):
    __tablename__ = "incidents"

    incident_id = Column(Integer, primary_key=True, index=True)
    case_id = Column(Integer, ForeignKey("cases.case_id"), nullable=True)
    incident_type = Column(SQLEnum(IncidentType), nullable=False)
    location_text = Column(String(255))
    latitude = Column(String(20))
    longitude = Column(String(20))
    incident_date = Column(String(20), nullable=False)
    incident_time = Column(String(10))
    description = Column(Text)
    reported_by = Column(String(100))
    reporter_phone = Column(String(20))
    reporter_address = Column(String(255))
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    case = relationship("Case", back_populates="incidents")


class Suspect(Base):
    __tablename__ = "suspects"

    suspect_id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50), nullable=False)
    date_of_birth = Column(String(20))
    gender = Column(String(10))
    nationality = Column(String(50))
    address = Column(String(255))
    phone = Column(String(20))
    email = Column(String(100))
    photo_url = Column(String(255))
    criminal_history = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    cases = relationship("CaseSuspect", back_populates="suspect")


class CaseSuspect(Base):
    __tablename__ = "case_suspects"

    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(Integer, ForeignKey("cases.case_id"), nullable=False)
    suspect_id = Column(Integer, ForeignKey("suspects.suspect_id"), nullable=False)
    role_in_case = Column(String(50), default="suspect")
    arrest_date = Column(String(20))
    bail_status = Column(String(50))
    is_primary = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    case = relationship("Case", back_populates="suspects")
    suspect = relationship("Suspect", back_populates="cases")


class Evidence(Base):
    __tablename__ = "evidence"

    evidence_id = Column(Integer, primary_key=True, index=True)
    case_id = Column(Integer, ForeignKey("cases.case_id"), nullable=False)
    barcode = Column(String(50), unique=True, nullable=False, index=True)
    description = Column(String(255))
    evidence_type = Column(String(50), nullable=False)
    location_found = Column(String(255))
    collected_date = Column(String(20))
    collected_by = Column(Integer, ForeignKey("users.user_id"))
    status = Column(SQLEnum(EvidenceStatus), default=EvidenceStatus.COLLECTED)
    storage_location = Column(String(100))
    lab_results = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    case = relationship("Case", back_populates="evidence")
    collector = relationship("User", foreign_keys=[collected_by])
    custody_logs = relationship("EvidenceCustodyLog", back_populates="evidence", cascade="all, delete-orphan")


class EvidenceCustodyLog(Base):
    __tablename__ = "evidence_custody_log"

    log_id = Column(Integer, primary_key=True, index=True)
    evidence_id = Column(Integer, ForeignKey("evidence.evidence_id"), nullable=False)
    custodian_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    custody_action = Column(String(50), nullable=False)
    from_location = Column(String(100))
    to_location = Column(String(100))
    notes = Column(Text)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())

    evidence = relationship("Evidence", back_populates="custody_logs")
    custodian = relationship("User")


class Victim(Base):
    __tablename__ = "victims"

    victim_id = Column(Integer, primary_key=True, index=True)
    case_id = Column(Integer, ForeignKey("cases.case_id"), nullable=False)
    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50), nullable=False)
    date_of_birth = Column(String(20))
    gender = Column(String(10))
    phone = Column(String(20))
    email = Column(String(100))
    address = Column(String(255))
    statement = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    case = relationship("Case", back_populates="victims")


class Witness(Base):
    __tablename__ = "witnesses"

    witness_id = Column(Integer, primary_key=True, index=True)
    case_id = Column(Integer, ForeignKey("cases.case_id"), nullable=False)
    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50), nullable=False)
    phone = Column(String(20))
    address = Column(String(255))
    statement = Column(Text)
    is_anonymous = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    case = relationship("Case", back_populates="witnesses")


class CaseNote(Base):
    __tablename__ = "case_notes"

    note_id = Column(Integer, primary_key=True, index=True)
    case_id = Column(Integer, ForeignKey("cases.case_id"), nullable=False)
    officer_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    note_type = Column(String(50), default="general")
    content = Column(Text, nullable=False)
    is_confidential = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    case = relationship("Case", back_populates="notes")
    officer = relationship("User")


class Document(Base):
    __tablename__ = "documents"

    document_id = Column(Integer, primary_key=True, index=True)
    case_id = Column(Integer, ForeignKey("cases.case_id"), nullable=False)
    uploaded_by = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    document_type = Column(String(50))
    file_name = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer)
    mime_type = Column(String(100))
    description = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    case = relationship("Case", back_populates="documents")
    uploader = relationship("User")


class Notification(Base):
    __tablename__ = "notifications"

    notification_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    case_id = Column(Integer, ForeignKey("cases.case_id"))
    notification_type = Column(String(50), nullable=False)
    title = Column(String(255), nullable=False)
    message = Column(Text)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="notifications")
    case = relationship("Case", back_populates="notifications")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    audit_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.user_id"))
    action_type = Column(String(50), nullable=False)
    entity_type = Column(String(50), nullable=False)
    entity_id = Column(Integer)
    old_value = Column(JSON)
    new_value = Column(JSON)
    ip_address = Column(String(50))
    user_agent = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="audit_logs")
