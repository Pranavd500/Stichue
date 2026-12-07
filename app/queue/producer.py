"""Job producer for enqueueing submissions."""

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
        
        Args:
            submission_id: Submission ID to enqueue
        """
        redis = get_redis()
        # Push to queue (left push for FIFO)
        redis.lpush(JobProducer.QUEUE_KEY, submission_id)
        logger.info("job_enqueued", submission_id=submission_id)

    @staticmethod
    def enqueue_job(submission_id: int) -> None:
        """Alias for enqueue for compatibility."""
        JobProducer.enqueue(submission_id)

    @staticmethod
    def get_queue_depth() -> int:
        """Get number of pending jobs."""
        redis = get_redis()
        return redis.llen(JobProducer.QUEUE_KEY)
