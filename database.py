"""
database.py
-----------
Database engine / session management.

By default the application uses SQLite (zero-config, file based) which is
perfect for local development, demos, and resume/GitHub projects.

For production, set the environment variable DATABASE_URL to a PostgreSQL
connection string, e.g.:

    export DATABASE_URL="postgresql+psycopg2://user:password@host:5432/grc_db"

and the application will transparently switch to PostgreSQL.
"""

import os
from contextlib import contextmanager

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from models import Base

# --------------------------------------------------------------------------
# Engine configuration
# --------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_SQLITE_URL = f"sqlite:///{os.path.join(BASE_DIR, 'grc_compliance.db')}"

DATABASE_URL = os.environ.get("DATABASE_URL", DEFAULT_SQLITE_URL)

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args, echo=False)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def init_db():
    """Create all tables if they do not already exist."""
    Base.metadata.create_all(bind=engine)


@contextmanager
def get_session():
    """Context-manager style session for scripts / utilities."""
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def get_db():
    """Simple session factory used across Streamlit pages.

    Streamlit re-runs the whole script on every interaction, so instead of
    holding a long-lived session we open a lightweight one per call and rely
    on SQLite/PostgreSQL to handle the short transaction efficiently.
    """
    return SessionLocal()
