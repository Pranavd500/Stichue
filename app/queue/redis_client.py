"""Redis connection singleton."""

import redis
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class RedisClient:
    """Singleton Redis client."""
    
    _instance = None
    _client = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(RedisClient, cls).__new__(cls)
        return cls._instance
    
    def get_client(self):
        """Get or create Redis client (lazy initialization)."""
        if self._client is None:
            try:
                self._client = redis.from_url(settings.redis_url, decode_responses=False)
                # Test connection
                self._client.ping()
                logger.info("redis_connected", url=settings.redis_url)
            except Exception as e:
                logger.warning("redis_connection_deferred", error=str(e), url=settings.redis_url)
                # Return dummy client, will fail at runtime if used
                self._client = redis.from_url(settings.redis_url, decode_responses=False)
        return self._client


_redis_client = RedisClient()


def get_redis() -> redis.Redis:
    """Get Redis client instance."""
    return _redis_client.get_client()

