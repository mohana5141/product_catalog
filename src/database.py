"""Database engine and session management."""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from src.config import get_settings
from src.models import Base

_settings = get_settings()
engine = create_engine(
    _settings.database_url,
    pool_pre_ping=True,
    echo=_settings.debug,
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def create_tables():
    """Create all tables. Call on startup."""
    Base.metadata.create_all(bind=engine)


def get_db_session() -> Session:
    """Return a new database session (for use outside UoW)."""
    return SessionLocal()
