"""Job producer for enqueueing submissions."""

import json
from app.queue.redis_client import get_redis
from app.core.logging import get_logger

logger = get_logger(__name__)


class JobProducer:
    """Enqueue submission jobs to Redis."""

    QUEUE_KEY = "pending_jobs"
    SUBMISSION_STATUS_KEY = "submission:{id}:status"

    @staticmethod
    def enqueue(submission_id: int) -> None:
        """
        Enqueue a submission for processing.
        
        Uses Redis LPUSH to prepend job to queue.
        Worker will BRPOP to get job from other end.
        
        Args:
            submission_id: Submission ID to enqueue
        """
        redis = get_redis()
        
        try:
            # Enqueue job
            redis.lpush(JobProducer.QUEUE_KEY, submission_id)
            
            logger.info(
                "job_enqueued",
                submission_id=submission_id,
                queue_depth=redis.llen(JobProducer.QUEUE_KEY),
            )
        except Exception as e:
            logger.error(
                "job_enqueue_failed",
                submission_id=submission_id,
                error=str(e),
            )
            raise

    @staticmethod
    def get_queue_depth() -> int:
        """Get number of pending jobs."""
        redis = get_redis()
        return redis.llen(JobProducer.QUEUE_KEY)
