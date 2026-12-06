"""FastAPI dependency injection."""

from sqlalchemy.orm import Session
from app.db import get_db as _get_db
from app.queue.redis_client import get_redis


def get_db() -> Session:
    """Dependency for database session."""
    return _get_db()


def get_redis_client():
    """Dependency for Redis client."""
    return get_redis()
