"""
utils.py
--------
Shared helper functions used across pages:
    * Risk scoring & severity color coding
    * Compliance score calculation
    * CSV export helpers
    * File upload validation
    * Notification generation
"""

import os
from datetime import date, timedelta

import pandas as pd

from database import get_db
from models import Control, Risk, Audit, Evidence, Notification

ALLOWED_EVIDENCE_EXTENSIONS = {
    ".pdf", ".doc", ".docx", ".xls", ".xlsx", ".png", ".jpg", ".jpeg"
}
MAX_FILE_SIZE_MB = 20

UPLOAD_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uploads")
REPORT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reports")

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(REPORT_DIR, exist_ok=True)


# --------------------------------------------------------------------------
# RISK HELPERS
# --------------------------------------------------------------------------
def calculate_risk_score(likelihood: int, impact: int) -> int:
    return int(likelihood) * int(impact)


def risk_severity(score: int) -> str:
    if score >= 15:
        return "High"
    elif score >= 8:
        return "Medium"
    return "Low"


SEVERITY_COLORS = {
    "High": "#e74c3c",
    "Medium": "#f39c12",
    "Low": "#2ecc71",
}


# --------------------------------------------------------------------------
# COMPLIANCE SCORE
# --------------------------------------------------------------------------
def compliance_score(framework_id: int | None = None) -> dict:
    """Return compliance metrics, optionally scoped to a single framework."""
    db = get_db()
    try:
        query = db.query(Control)
        if framework_id:
            query = query.filter(Control.framework_id == framework_id)
        controls = query.all()

        total_applicable = [c for c in controls if c.implementation_status != "Not Applicable"]
        implemented = [c for c in total_applicable if c.implementation_status == "Implemented"]
        in_progress = [c for c in total_applicable if c.implementation_status == "In Progress"]
        not_started = [c for c in total_applicable if c.implementation_status == "Not Started"]

        total = len(total_applicable)
        score = round((len(implemented) / total) * 100, 1) if total else 0.0

        return {
            "total_controls": len(controls),
            "total_applicable": total,
            "implemented": len(implemented),
            "in_progress": len(in_progress),
            "not_started": len(not_started),
            "score": score,
        }
    finally:
        db.close()


def compliance_badge(score: float) -> str:
    if score >= 90:
        return "🟢 Excellent"
    elif score >= 70:
        return "🟡 Good"
    elif score >= 40:
        return "🟠 Needs Improvement"
    return "🔴 Critical"


# --------------------------------------------------------------------------
# FILE VALIDATION
# --------------------------------------------------------------------------
def validate_evidence_file(uploaded_file) -> tuple[bool, str]:
    if uploaded_file is None:
        return False, "No file selected."

    ext = os.path.splitext(uploaded_file.name)[1].lower()
    if ext not in ALLOWED_EVIDENCE_EXTENSIONS:
        return False, f"File type '{ext}' is not allowed."

    size_mb = uploaded_file.size / (1024 * 1024)
    if size_mb > MAX_FILE_SIZE_MB:
        return False, f"File exceeds max size of {MAX_FILE_SIZE_MB} MB."

    return True, "OK"


def save_evidence_file(uploaded_file) -> str:
    """Persist an uploaded file to disk and return its stored path."""
    safe_name = uploaded_file.name.replace(" ", "_")
    timestamp = pd.Timestamp.now().strftime("%Y%m%d%H%M%S")
    filename = f"{timestamp}_{safe_name}"
    path = os.path.join(UPLOAD_DIR, filename)
    with open(path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    return path


# --------------------------------------------------------------------------
# CSV EXPORT
# --------------------------------------------------------------------------
def dataframe_to_csv_bytes(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8")


# --------------------------------------------------------------------------
# NOTIFICATIONS
# --------------------------------------------------------------------------
def generate_notifications():
    """Scan the database for events worth notifying about and persist them.

    Triggers:
        * Control review date within the next 7 days
        * Audit starting within the next 7 days
        * Control implemented with zero evidence uploaded
        * High risk (score >= 15) detected
    """
    db = get_db()
    created = 0
    try:
        today = date.today()
        soon = today + timedelta(days=7)

        # Review date approaching
        for c in db.query(Control).filter(
            Control.review_date <= soon, Control.review_date >= today
        ):
            msg = f"Review date for control '{c.control_id}' is approaching ({c.review_date})."
            if not db.query(Notification).filter(Notification.message == msg).first():
                db.add(Notification(message=msg, category="Warning"))
                created += 1

        # Upcoming audits
        for a in db.query(Audit).filter(
            Audit.start_date <= soon, Audit.start_date >= today, Audit.status == "Planned"
        ):
            msg = f"Audit '{a.audit_name}' starts soon ({a.start_date})."
            if not db.query(Notification).filter(Notification.message == msg).first():
                db.add(Notification(message=msg, category="Info"))
                created += 1

        # Missing evidence for implemented controls
        for c in db.query(Control).filter(Control.implementation_status == "Implemented"):
            if not db.query(Evidence).filter(Evidence.control_id == c.id).first():
                msg = f"Control '{c.control_id}' is marked Implemented but has no evidence uploaded."
                if not db.query(Notification).filter(Notification.message == msg).first():
                    db.add(Notification(message=msg, category="Warning"))
                    created += 1

        # High risk detected
        for r in db.query(Risk).filter(Risk.risk_score >= 15, Risk.status == "Open"):
            msg = f"High risk detected: '{r.risk_name}' (score {r.risk_score})."
            if not db.query(Notification).filter(Notification.message == msg).first():
                db.add(Notification(message=msg, category="Critical"))
                created += 1

        db.commit()
        return created
    finally:
        db.close()
