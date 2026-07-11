"""
auth.py
-------
Authentication and Role-Based Access Control (RBAC) helpers.

Security measures implemented:
    * Passwords are never stored in plain text -> salted SHA-256 hash
      (swap in bcrypt/argon2 for production if desired, see note below).
    * A random per-user salt is generated with `secrets.token_hex`.
    * Session state is used to track the logged-in user for the duration
      of the browser session only.
    * `require_role` acts as a guard clause that Streamlit pages call at
      the top of the script to enforce RBAC.

NOTE ON PRODUCTION HARDENING:
    For a production deployment, replace `hash_password` /
    `verify_password` with a vetted library such as `bcrypt` or
    `passlib`. SHA-256 + salt is used here to keep the project
    dependency-light for demo / educational purposes.
"""

import hashlib
import secrets

import streamlit as st

from database import get_db
from models import User

ROLE_PERMISSIONS = {
    "Admin": {
        "manage_users", "manage_controls", "manage_risks", "manage_audits",
        "upload_evidence", "view_dashboard", "generate_reports", "manage_frameworks",
    },
    "Auditor": {
        "manage_audits", "upload_evidence", "view_dashboard",
        "generate_reports", "view_controls", "view_risks",
    },
    "Employee": {
        "upload_evidence", "view_dashboard", "view_controls", "view_risks",
    },
}


def hash_password(password: str, salt: str | None = None) -> tuple[str, str]:
    """Return (hash, salt) for a given plaintext password."""
    if salt is None:
        salt = secrets.token_hex(16)
    digest = hashlib.sha256((salt + password).encode("utf-8")).hexdigest()
    return digest, salt


def verify_password(password: str, stored_hash: str, salt: str) -> bool:
    digest, _ = hash_password(password, salt)
    return secrets.compare_digest(digest, stored_hash)


def login(username: str, password: str):
    """Attempt to log a user in. Returns the User object on success, else None."""
    db = get_db()
    try:
        user = db.query(User).filter(
            User.username == username.strip(), User.is_active.is_(True)
        ).first()
        if user and verify_password(password, user.password_hash, user.salt):
            return user
        return None
    finally:
        db.close()


def create_user(username, full_name, email, password, role="Employee"):
    db = get_db()
    try:
        if db.query(User).filter(User.username == username).first():
            return False, "Username already exists."
        pw_hash, salt = hash_password(password)
        user = User(
            username=username, full_name=full_name, email=email,
            password_hash=pw_hash, salt=salt, role=role,
        )
        db.add(user)
        db.commit()
        return True, "User created successfully."
    except Exception as exc:  # noqa: BLE001
        db.rollback()
        return False, f"Error creating user: {exc}"
    finally:
        db.close()


def is_logged_in() -> bool:
    return st.session_state.get("user") is not None


def current_user():
    return st.session_state.get("user")


def has_permission(permission: str) -> bool:
    user = current_user()
    if not user:
        return False
    return permission in ROLE_PERMISSIONS.get(user["role"], set())


def logout():
    for key in ("user",):
        if key in st.session_state:
            del st.session_state[key]


def require_login():
    """Guard clause for pages: stop rendering if the user is not logged in."""
    if not is_logged_in():
        st.warning("🔒 Please log in from the main page to access this section.")
        st.stop()


def require_permission(permission: str):
    """Guard clause for pages that need a specific RBAC permission."""
    require_login()
    if not has_permission(permission):
        st.error("⛔ You do not have permission to access this page.")
        st.stop()
