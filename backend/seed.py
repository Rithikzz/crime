"""
Database seed script - creates initial data
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from sqlalchemy.orm import Session
from app.db.session import SessionLocal, engine, Base
from app.models.user import Role, Department, User
from app.models.fir import FIR
from app.models.case import Case
from app.models.criminal import Criminal
from app.core.security import get_password_hash
import logging
import json

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_roles(db: Session) -> None:
    """Create default roles"""
    roles_data = [
        {
            "role_name": "system_admin",
            "description": "Full system administrator with all permissions",
            "permissions": json.dumps([
                "user_management", "role_management", "department_management",
                "case_management", "fir_management", "evidence_management",
                "criminal_management", "report_generation", "data_export",
                "system_configuration", "audit_view", "case_approval"
            ])
        },
        {
            "role_name": "admin",
            "description": "Administrator with management capabilities",
            "permissions": json.dumps([
                "user_management", "case_management", "fir_management",
                "evidence_management", "criminal_management", "report_generation",
                "data_export", "audit_view", "case_approval"
            ])
        },
        {
            "role_name": "department_head",
            "description": "Department head with oversight capabilities",
            "permissions": json.dumps([
                "case_management", "fir_management", "evidence_management",
                "criminal_management", "report_generation", "data_export",
                "case_approval"
            ])
        },
        {
            "role_name": "investigation_officer",
            "description": "Officer conducting investigations",
            "permissions": json.dumps([
                "case_view", "case_update", "fir_create", "fir_view",
                "evidence_management", "criminal_management", "note_add",
                "report_view"
            ])
        },
        {
            "role_name": "police_officer",
            "description": "Standard police officer",
            "permissions": json.dumps([
                "case_view", "fir_create", "fir_view", "note_add", "evidence_view"
            ])
        },
        {
            "role_name": "forensic_expert",
            "description": "Forensic laboratory expert",
            "permissions": json.dumps([
                "evidence_view", "evidence_update", "lab_result_add"
            ])
        },
        {
            "role_name": "data_analyst",
            "description": "Data analyst with read-only access",
            "permissions": json.dumps([
                "case_view", "fir_view", "report_view", "data_export", "dashboard_view"
            ])
        }
    ]
    
    for role_data in roles_data:
        existing = db.query(Role).filter(Role.role_name == role_data["role_name"]).first()
        if not existing:
            role = Role(**role_data)
            db.add(role)
            logger.info(f"Created role: {role_data['role_name']}")
    
    db.commit()


def create_departments(db: Session) -> None:
    """Create default departments"""
    departments_data = [
        {"department_name": "Criminal Investigation", "location": "Main Station, Floor 3", "contact_number": "555-0100"},
        {"department_name": "Homicide", "location": "Main Station, Floor 4", "contact_number": "555-0200"},
        {"department_name": "Traffic Police", "location": "Traffic Division", "contact_number": "555-0300"},
        {"department_name": "Cybercrime", "location": "Tech Hub Building", "contact_number": "555-0400"},
        {"department_name": "Forensics Lab", "location": "Science Building, Block B", "contact_number": "555-0500"},
        {"department_name": "Patrol Division", "location": "All Districts", "contact_number": "555-0600"},
        {"department_name": "Drug Enforcement", "location": "Special Ops Center", "contact_number": "555-0700"},
        {"department_name": "Womens Cell", "location": "Main Station, Floor 2", "contact_number": "555-0800"},
    ]
    
    for dept_data in departments_data:
        existing = db.query(Department).filter(
            Department.department_name == dept_data["department_name"]
        ).first()
        if not existing:
            dept = Department(**dept_data)
            db.add(dept)
            logger.info(f"Created department: {dept_data['department_name']}")
    
    db.commit()


def create_admin_user(db: Session) -> None:
    """Create admin user"""
    admin_role = db.query(Role).filter(Role.role_name == "system_admin").first()
    criminal_investigation = db.query(Department).filter(
        Department.department_name == "Criminal Investigation"
    ).first()
    
    if not admin_role or not criminal_investigation:
        logger.error("Required role or department not found")
        return
    
    existing = db.query(User).filter(User.username == "admin").first()
    if not existing:
        admin = User(
            username="admin",
            email="admin@crms.local",
            password_hash=get_password_hash("admin123"),
            first_name="System",
            last_name="Administrator",
            badge_number="ADMIN-001",
            role_id=admin_role.role_id,
            department_id=criminal_investigation.department_id,
            is_active=True,
            is_verified=True
        )
        db.add(admin)
        logger.info("Created admin user: admin / admin123")
    
    db.commit()


def create_sample_officers(db: Session) -> None:
    """Create sample officers"""
    officer_role = db.query(Role).filter(Role.role_name == "investigation_officer").first()
    criminal_investigation = db.query(Department).filter(
        Department.department_name == "Criminal Investigation"
    ).first()
    homicide = db.query(Department).filter(
        Department.department_name == "Homicide"
    ).first()
    
    if not officer_role:
        return
    
    officers = [
        {"username": "jsmith", "email": "jsmith@crms.local", "first_name": "John", "last_name": "Smith", "badge": "DET-001", "dept": criminal_investigation},
        {"username": "jjones", "email": "jjones@crms.local", "first_name": "Jane", "last_name": "Jones", "badge": "DET-002", "dept": criminal_investigation},
        {"username": "blee", "email": "blee@crms.local", "first_name": "Bob", "last_name": "Lee", "badge": "DET-003", "dept": homicide},
        {"username": "awilliams", "email": "awilliams@crms.local", "first_name": "Alice", "last_name": "Williams", "badge": "DET-004", "dept": criminal_investigation},
        {"username": "mjohnson", "email": "mjohnson@crms.local", "first_name": "Mike", "last_name": "Johnson", "badge": "PO-001", "dept": criminal_investigation},
    ]
    
    for officer_data in officers:
        existing = db.query(User).filter(User.username == officer_data["username"]).first()
        if not existing:
            officer = User(
                username=officer_data["username"],
                email=officer_data["email"],
                password_hash=get_password_hash("password123"),
                first_name=officer_data["first_name"],
                last_name=officer_data["last_name"],
                badge_number=officer_data["badge"],
                role_id=officer_role.role_id,
                department_id=officer_data["dept"].department_id if officer_data["dept"] else None,
                is_active=True,
                is_verified=True
            )
            db.add(officer)
            logger.info(f"Created officer: {officer_data['username']} / password123")
    
    db.commit()


def seed_database():
    """Main function to seed database"""
    logger.info("Starting database seed...")
    
    logger.info("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    logger.info("Tables created successfully")
    
    with SessionLocal() as db:
        create_roles(db)
        create_departments(db)
        create_admin_user(db)
        create_sample_officers(db)
    
    logger.info("Database seeding completed!")
    logger.info("\nDefault Credentials:")
    logger.info("  Username: admin")
    logger.info("  Password: admin123")


if __name__ == "__main__":
    seed_database()
