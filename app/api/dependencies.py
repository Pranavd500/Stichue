"""FastAPI dependency injection."""

from typing import Generator
from sqlalchemy.orm import Session
from app.db import SessionLocal
from app.queue.redis_client import get_redis


def get_db() -> Generator[Session, None, None]:
    """Dependency for database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_redis_client():
    """Dependency for Redis client."""
    return get_redis()
