"""Worker process for executing submissions."""

import signal
import sys
from sqlalchemy.orm import Session

from app.db import SessionLocal
from app.queue.redis_client import get_redis
from app.services import SubmissionService, JudgeService
from app.runner.docker_runner import DockerRunner
from app.core.logging import get_logger

logger = get_logger(__name__)


class JobWorker:
    """
    Worker process that:
    1. Pops jobs from Redis queue
    2. Executes submission against test cases
    3. Saves results to database
    4. Updates submission status
    """

    QUEUE_KEY = "pending_jobs"
    TIMEOUT_SECONDS = 5

    def __init__(self):
        """Initialize worker."""
        self.redis = get_redis()
        self.runner = DockerRunner()
        self.db = SessionLocal()
        self._should_exit = False

        # Setup signal handlers
        signal.signal(signal.SIGTERM, self._handle_shutdown)
        signal.signal(signal.SIGINT, self._handle_shutdown)

    def _handle_shutdown(self, signum, frame):
        """Handle graceful shutdown."""
        logger.info("worker_shutdown_requested", signal=signum)
        self._should_exit = True

    def start(self):
        """Start worker loop."""
        logger.info("worker_started")
        
        while not self._should_exit:
            self._process_one_job()
        
        logger.info("worker_stopped")

    def _process_one_job(self):
        """
        Pop one job and process it.
        
        Steps:
        1. BRPOP job from queue with timeout
        2. Load submission from DB
        3. Update status to RUNNING
        4. For each test case:
           - Execute code
           - Evaluate verdict
           - Save result
        5. Aggregate verdicts
        6. Update submission to COMPLETED/FAILED
        """
        # TODO: Implement job processing
        pass

    def _execute_submission(
        self,
        db: Session,
        submission_id: int,
    ) -> None:
        """Execute all test cases for a submission."""
        # TODO: Implement
        pass
