"""Health check endpoint."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.api.dependencies import get_db, get_redis_client
from app.core.logging import get_logger
from app.core.config import settings
from app.runner.docker_runner import DockerRunner

router = APIRouter()
logger = get_logger(__name__)


@router.get("/health")
def health_check(db: Session = Depends(get_db), redis = Depends(get_redis_client)):
    """
    Health check endpoint.
    
    Checks:
    - Database connectivity
    - Redis connectivity
    - Docker daemon connectivity
    - API server responsiveness
    
    Returns:
    - 200 OK if all healthy
    - 503 Service Unavailable if any check fails
    """
    dependencies = {}
    all_healthy = True
    
    # Check database
    try:
        db.execute(text("SELECT 1"))
        dependencies["database"] = "ok"
        logger.debug("health_check_database_ok")
    except Exception as e:
        dependencies["database"] = str(e)
        all_healthy = False
        logger.error("health_check_database_failed", error=str(e))
    
    # Check Redis
    try:
        redis.ping()
        dependencies["redis"] = "ok"
        logger.debug("health_check_redis_ok")
    except Exception as e:
        dependencies["redis"] = str(e)
        all_healthy = False
        logger.error("health_check_redis_failed", error=str(e))
    
    # Check Docker (warning only, not critical)
    try:
        runner = DockerRunner()
        if runner.health_check():
            dependencies["docker"] = "ok"
            logger.debug("health_check_docker_ok")
        else:
            dependencies["docker"] = "not responding"
            logger.warning("health_check_docker_not_responding")
    except Exception as e:
        dependencies["docker"] = f"warning: {str(e)}"
        logger.warning("health_check_docker_failed", error=str(e))
        # Docker failure is not critical for health check
    
    if all_healthy:
        logger.info("health_check_passed")
        return {
            "status": "healthy",
            "version": settings.app_version,
            "dependencies": dependencies,
        }
    else:
        logger.warning("health_check_failed", dependencies=dependencies)
        raise HTTPException(
            status_code=503,
            detail="One or more dependencies unhealthy",
        )
