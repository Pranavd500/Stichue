"""Worker process for executing submissions - Cloud compatible."""

import signal
import time

from app.queue.redis_client import get_redis
from app.runner.subprocess_runner import SubprocessRunner
from app.core.logging import get_logger

logger = get_logger(__name__)


class JobWorker:
    """Worker for processing code submissions."""

    QUEUE_KEY = "pending_jobs"
    TIMEOUT_SECONDS = 5

    def __init__(self):
        """Initialize worker without connecting to database on startup."""
        self.redis = get_redis()
        logger.info("redis_connected")
        
        # Lazy initialize database
        self.db = None
        
        # Try to initialize code runner
        try:
            self.runner = SubprocessRunner()
            logger.info("subprocess_runner_initialized")
        except Exception as e:
            logger.warning("subprocess_runner_initialization_failed", error=str(e))
            self.runner = None
        
        self._should_exit = False
        self._worker_id = f"worker-{int(time.time() * 1000)}"
        self._last_db_poll = 0

        signal.signal(signal.SIGTERM, self._handle_shutdown)
        signal.signal(signal.SIGINT, self._handle_shutdown)

    def _get_db(self):
        """Lazy initialize database connection on first use."""
        if self.db is None:
            from app.db import SessionLocal
            self.db = SessionLocal()
            logger.info("database_connected", worker_id=self._worker_id)
        return self.db

    def _handle_shutdown(self, signum, frame):
        """Handle graceful shutdown."""
        logger.info("worker_shutdown_requested", signal=signum, worker_id=self._worker_id)
        self._should_exit = True

    def start(self):
        """Start worker loop."""
        logger.info("worker_started", worker_id=self._worker_id)
        
        while not self._should_exit:
            try:
                self._process_one_job()
            except KeyboardInterrupt:
                self._should_exit = True
            except Exception as e:
                logger.error("worker_error", error=str(e), worker_id=self._worker_id)
        
        logger.info("worker_stopped", worker_id=self._worker_id)

    def _process_one_job(self):
        """Pop and process one job from queue, with database fallback."""
        try:
            # Try Redis first
            result = self.redis.brpop(self.QUEUE_KEY, timeout=self.TIMEOUT_SECONDS)
            
            if result is not None:
                _, submission_id_bytes = result
                submission_id = int(submission_id_bytes.decode())
                logger.info("job_received_from_redis", submission_id=submission_id, worker_id=self._worker_id)
                db = self._get_db()
                self._execute_submission(db, submission_id)
            else:
                # Redis timeout - poll database for QUEUED submissions
                now = time.time()
                if now - self._last_db_poll > 2:  # Poll DB every 2 seconds
                    self._last_db_poll = now
                    db = self._get_db()
                    submission_id = self._get_queued_submission_from_db(db)
                    if submission_id:
                        logger.info("job_received_from_db", submission_id=submission_id, worker_id=self._worker_id)
                        self._execute_submission(db, submission_id)
                        
        except Exception as e:
            logger.error("job_processing_error", error=str(e), worker_id=self._worker_id)

    def _get_queued_submission_from_db(self, db):
        """Get oldest QUEUED submission from database."""
        try:
            from app.models import Submission
            from app.schemas import SubmissionStatus
            
            submission = db.query(Submission).filter(
                Submission.status == SubmissionStatus.QUEUED.value
            ).order_by(Submission.created_at).first()
            
            return submission.id if submission else None
        except Exception as e:
            logger.warning("db_poll_error", error=str(e))
            return None

    def _execute_submission(self, db, submission_id):
        """Execute all test cases for a submission."""
        try:
            from app.services import SubmissionService, JudgeService, ProblemService
            
            submission = SubmissionService.get_submission(db, submission_id)
            if not submission:
                logger.error("submission_not_found", submission_id=submission_id)
                return
            
            problem = ProblemService.get_problem(db, submission.problem_id)
            if not problem:
                logger.error("problem_not_found", problem_id=submission.problem_id)
                SubmissionService.mark_failed(db, submission_id, "Problem not found")
                return
            
            SubmissionService.mark_running(db, submission_id)
            
            test_cases = ProblemService.get_test_cases(db, problem.id)
            if not test_cases:
                logger.error("no_test_cases", problem_id=problem.id)
                SubmissionService.mark_failed(db, submission_id, "No test cases")
                return
            
            verdicts = []
            total_time_ms = 0
            max_memory_kb = 0
            
            for test_case in test_cases:
                try:
                    exec_result = self.runner.execute(
                        language=submission.language,
                        code=submission.source_code,
                        stdin=test_case.input,
                        time_limit_ms=problem.time_limit_ms,
                        memory_limit_mb=problem.memory_limit_mb,
                    )
                    
                    verdict = JudgeService.evaluate(exec_result, test_case.expected_output)
                    verdicts.append(verdict)
                    
                    total_time_ms += exec_result.time_ms
                    max_memory_kb = max(max_memory_kb, exec_result.memory_kb)
                    
                    SubmissionService.save_result(
                        db, submission_id, test_case.id, verdict.value,
                        stdout=exec_result.stdout, stderr=exec_result.stderr,
                        exit_code=exec_result.exit_code,
                        time_ms=exec_result.time_ms, memory_kb=exec_result.memory_kb,
                    )
                    
                    if verdict.value != "ACCEPTED":
                        break
                    
                except Exception as e:
                    logger.error("test_case_error", submission_id=submission_id, error=str(e))
                    verdicts.append("INTERNAL_ERROR")
                    break
            
            final_verdict = JudgeService.aggregate_verdicts(verdicts)
            SubmissionService.mark_completed(db, submission_id, final_verdict.value, total_time_ms, max_memory_kb)
            
            logger.info("submission_completed", submission_id=submission_id, verdict=final_verdict.value)
            
        except Exception as e:
            logger.error("execution_failed", submission_id=submission_id, error=str(e))
            try:
                from app.services import SubmissionService
                SubmissionService.mark_failed(db, submission_id, str(e))
            except:
                pass
