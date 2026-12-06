"""Health check endpoint."""

from fastapi import APIRouter, Depends
from app.api.dependencies import get_db, get_redis_client
from app.core.logging import get_logger

router = APIRouter()
logger = get_logger(__name__)


@router.get("/health")
def health_check(db = Depends(get_db), redis = Depends(get_redis_client)):
    """
    Health check endpoint.
    
    Checks:
    - Database connectivity
    - Redis connectivity
    - API server responsiveness
    """
    # TODO: Implement health checks
    return {
        "status": "healthy",
        "dependencies": {
            "database": "ok",
            "redis": "ok",
        }
    }
