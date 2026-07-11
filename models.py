"""
models.py
---------
SQLAlchemy ORM models for the GRC Compliance Management System.

Tables:
    users           -> application users (Admin / Auditor / Employee)
    frameworks      -> compliance frameworks (ISO 27001, SOC 2, PCI DSS, NIST CSF)
    controls        -> compliance checklist / controls
    risks           -> risk register entries
    audits          -> audit engagements
    findings        -> audit findings linked to an audit
    evidence        -> uploaded evidence files linked to a control
    notifications   -> system generated notifications
"""

from datetime import datetime, date

from sqlalchemy import (
    Column, Integer, String, Float, Boolean, Date, DateTime,
    ForeignKey, Text
)
from sqlalchemy.orm import relationship, declarative_base

Base = declarative_base()


# --------------------------------------------------------------------------
# USERS
# --------------------------------------------------------------------------
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    full_name = Column(String(120), nullable=False)
    email = Column(String(120), unique=True, nullable=False)
    password_hash = Column(String(256), nullable=False)
    salt = Column(String(64), nullable=False)
    role = Column(String(20), nullable=False, default="Employee")  # Admin / Auditor / Employee
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<User {self.username} ({self.role})>"


# --------------------------------------------------------------------------
# FRAMEWORKS
# --------------------------------------------------------------------------
class Framework(Base):
    __tablename__ = "frameworks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50), unique=True, nullable=False)
    description = Column(Text, default="")
    total_required_controls = Column(Integer, default=0)

    controls = relationship("Control", back_populates="framework")


# --------------------------------------------------------------------------
# CONTROLS (Compliance Checklist)
# --------------------------------------------------------------------------
class Control(Base):
    __tablename__ = "controls"

    id = Column(Integer, primary_key=True, autoincrement=True)
    control_id = Column(String(30), unique=True, nullable=False)  # e.g. A.5.1
    control_name = Column(String(200), nullable=False)
    framework_id = Column(Integer, ForeignKey("frameworks.id"))
    category = Column(String(100))
    owner = Column(String(120))
    implementation_status = Column(String(30), default="Not Started")
    # Implemented / In Progress / Not Started / Not Applicable
    review_date = Column(Date, default=date.today)
    remarks = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    framework = relationship("Framework", back_populates="controls")
    evidence_items = relationship("Evidence", back_populates="control", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Control {self.control_id}>"


# --------------------------------------------------------------------------
# RISK REGISTER
# --------------------------------------------------------------------------
class Risk(Base):
    __tablename__ = "risks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    risk_id = Column(String(30), unique=True, nullable=False)  # e.g. RISK-001
    risk_name = Column(String(200), nullable=False)
    description = Column(Text, default="")
    likelihood = Column(Integer, nullable=False)  # 1-5
    impact = Column(Integer, nullable=False)      # 1-5
    risk_score = Column(Integer, nullable=False)  # likelihood * impact
    risk_owner = Column(String(120))
    mitigation_plan = Column(Text, default="")
    status = Column(String(30), default="Open")   # Open / Mitigated / Closed / Accepted
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    @property
    def severity(self):
        if self.risk_score >= 15:
            return "High"
        elif self.risk_score >= 8:
            return "Medium"
        return "Low"

    def __repr__(self):
        return f"<Risk {self.risk_id} score={self.risk_score}>"


# --------------------------------------------------------------------------
# AUDITS
# --------------------------------------------------------------------------
class Audit(Base):
    __tablename__ = "audits"

    id = Column(Integer, primary_key=True, autoincrement=True)
    audit_name = Column(String(200), nullable=False)
    auditor = Column(String(120))
    department = Column(String(120))
    framework_id = Column(Integer, ForeignKey("frameworks.id"))
    start_date = Column(Date)
    end_date = Column(Date)
    status = Column(String(30), default="Planned")  # Planned / In Progress / Completed
    created_at = Column(DateTime, default=datetime.utcnow)

    framework = relationship("Framework")
    findings = relationship("Finding", back_populates="audit", cascade="all, delete-orphan")


# --------------------------------------------------------------------------
# FINDINGS
# --------------------------------------------------------------------------
class Finding(Base):
    __tablename__ = "findings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    audit_id = Column(Integer, ForeignKey("audits.id"))
    finding_title = Column(String(200), nullable=False)
    description = Column(Text, default="")
    severity = Column(String(20), default="Medium")  # Critical / High / Medium / Low
    status = Column(String(20), default="Open")       # Open / Closed
    created_at = Column(DateTime, default=datetime.utcnow)

    audit = relationship("Audit", back_populates="findings")


# --------------------------------------------------------------------------
# EVIDENCE
# --------------------------------------------------------------------------
class Evidence(Base):
    __tablename__ = "evidence"

    id = Column(Integer, primary_key=True, autoincrement=True)
    control_id = Column(Integer, ForeignKey("controls.id"))
    file_name = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_type = Column(String(20))
    description = Column(Text, default="")
    uploaded_by = Column(String(120))
    upload_date = Column(DateTime, default=datetime.utcnow)

    control = relationship("Control", back_populates="evidence_items")


# --------------------------------------------------------------------------
# NOTIFICATIONS
# --------------------------------------------------------------------------
class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    message = Column(String(500), nullable=False)
    category = Column(String(30), default="Info")  # Info / Warning / Critical
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
