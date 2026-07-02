"""
Setup SQLAlchemy engine + session factory + Base declarative.
"""

# pyrefly: ignore [missing-import]
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import settings

if settings.DATABASE_URL.startswith("sqlite"):
    engine = create_engine(
        settings.DATABASE_URL, 
        connect_args={"check_same_thread": False}, 
        future=True
    )
else:
    engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True, future=True)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)


class Base(DeclarativeBase):
    pass


def get_db():
    """Dependency cho FastAPI: mở session, đóng lại sau khi request xong."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
