"""Redis connection singleton."""

import redis
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class RedisClient:
    """Singleton Redis client."""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(RedisClient, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance
    
    def _initialize(self):
        """Initialize Redis connection."""
        try:
            self.client = redis.from_url(settings.redis_url)
            self.client.ping()
            logger.info("redis_connected", url=settings.redis_url)
        except Exception as e:
            logger.error("redis_connection_failed", error=str(e))
            raise


redis_client = RedisClient().client


def get_redis() -> redis.Redis:
    """Get Redis client instance."""
    return redis_client
