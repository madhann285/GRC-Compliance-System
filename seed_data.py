"""
seed_data.py
------------
Populates the database with sample/demo data so the application is usable
immediately after cloning the repository.

Run with:
    python seed_data.py
"""

import random
from datetime import date, timedelta

from database import init_db, get_db
from models import User, Framework, Control, Risk, Audit, Finding, Notification
from auth import hash_password

FRAMEWORKS = [
    ("ISO 27001", "Information Security Management System standard.", 20),
    ("SOC 2", "Trust Services Criteria for service organizations.", 15),
    ("PCI DSS", "Payment Card Industry Data Security Standard.", 12),
    ("NIST CSF", "NIST Cybersecurity Framework.", 10),
]

STATUSES = ["Implemented", "In Progress", "Not Started", "Not Applicable"]
CATEGORIES = ["Access Control", "Asset Management", "Network Security",
              "Incident Response", "Business Continuity", "Data Protection",
              "Vendor Management", "Physical Security"]
OWNERS = ["A. Sharma", "R. Iyer", "S. Kapoor", "M. Nair", "P. Verma"]


def seed_users(db):
    demo_users = [
        ("admin", "System Administrator", "admin@grc-demo.local", "Admin@123", "Admin"),
        ("auditor", "Lead Auditor", "auditor@grc-demo.local", "Auditor@123", "Auditor"),
        ("employee", "Security Analyst", "employee@grc-demo.local", "Employee@123", "Employee"),
    ]
    for username, full_name, email, password, role in demo_users:
        if db.query(User).filter(User.username == username).first():
            continue
        pw_hash, salt = hash_password(password)
        db.add(User(
            username=username, full_name=full_name, email=email,
            password_hash=pw_hash, salt=salt, role=role,
        ))
    db.commit()


def seed_frameworks(db):
    fw_objs = {}
    for name, desc, total in FRAMEWORKS:
        fw = db.query(Framework).filter(Framework.name == name).first()
        if not fw:
            fw = Framework(name=name, description=desc, total_required_controls=total)
            db.add(fw)
            db.commit()
        fw_objs[name] = fw
    return fw_objs


def seed_controls(db, fw_objs):
    if db.query(Control).count() > 0:
        return
    control_no = 1
    for fw_name, fw in fw_objs.items():
        for i in range(1, 9):
            status = random.choice(STATUSES)
            review_date = date.today() + timedelta(days=random.randint(-10, 60))
            db.add(Control(
                control_id=f"{fw_name[:3].upper()}-{i:03d}",
                control_name=f"{random.choice(CATEGORIES)} Control #{control_no}",
                framework_id=fw.id,
                category=random.choice(CATEGORIES),
                owner=random.choice(OWNERS),
                implementation_status=status,
                review_date=review_date,
                remarks="Auto-generated sample control.",
            ))
            control_no += 1
    db.commit()


def seed_risks(db):
    if db.query(Risk).count() > 0:
        return
    risk_names = [
        "Unpatched Servers", "Weak Password Policy", "Phishing Susceptibility",
        "Unencrypted Data at Rest", "Third-Party Vendor Breach",
        "Insider Threat", "Misconfigured Cloud Storage", "Lack of MFA",
        "Outdated Firewall Rules", "No Backup Testing",
    ]
    for i, name in enumerate(risk_names, start=1):
        likelihood = random.randint(1, 5)
        impact = random.randint(1, 5)
        score = likelihood * impact
        status = random.choice(["Open", "Mitigated", "Closed", "Accepted"])
        db.add(Risk(
            risk_id=f"RISK-{i:03d}",
            risk_name=name,
            description=f"Risk related to {name.lower()}.",
            likelihood=likelihood,
            impact=impact,
            risk_score=score,
            risk_owner=random.choice(OWNERS),
            mitigation_plan="Review and remediate per security policy.",
            status=status,
        ))
    db.commit()


def seed_audits(db, fw_objs):
    if db.query(Audit).count() > 0:
        return
    for i, (fw_name, fw) in enumerate(fw_objs.items(), start=1):
        start = date.today() + timedelta(days=random.randint(-20, 20))
        end = start + timedelta(days=14)
        audit = Audit(
            audit_name=f"{fw_name} Annual Audit {date.today().year}",
            auditor="Lead Auditor",
            department=random.choice(["IT", "Security", "Operations"]),
            framework_id=fw.id,
            start_date=start,
            end_date=end,
            status=random.choice(["Planned", "In Progress", "Completed"]),
        )
        db.add(audit)
        db.commit()

        for j in range(1, 4):
            db.add(Finding(
                audit_id=audit.id,
                finding_title=f"Finding {j} - {fw_name}",
                description="Sample finding generated for demo purposes.",
                severity=random.choice(["Critical", "High", "Medium", "Low"]),
                status=random.choice(["Open", "Closed"]),
            ))
    db.commit()


def main():
    init_db()
    db = get_db()
    try:
        seed_users(db)
        fw_objs = seed_frameworks(db)
        seed_controls(db, fw_objs)
        seed_risks(db)
        seed_audits(db, fw_objs)
        print("✅ Database initialized and seeded successfully.")
        print("   Demo logins:")
        print("     Admin    -> username: admin    | password: Admin@123")
        print("     Auditor  -> username: auditor  | password: Auditor@123")
        print("     Employee -> username: employee | password: Employee@123")
    finally:
        db.close()


if __name__ == "__main__":
    main()
