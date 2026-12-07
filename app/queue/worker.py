"""Worker process for executing submissions."""

import signal
import sys
import time
from sqlalchemy.orm import Session

from app.db import SessionLocal
from app.queue.redis_client import get_redis
from app.services import SubmissionService, JudgeService, ProblemService
from app.runner.docker_runner import DockerRunner
from app.schemas import SubmissionStatus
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
<<<<<<< HEAD
        
        # Try to initialize Docker runner, but continue without it if unavailable
        try:
            self.runner = DockerRunner()
            logger.info("docker_runner_initialized")
        except Exception as e:
            logger.warning("docker_runner_initialization_failed", error=str(e))
            self.runner = None
        
=======
        self.runner = DockerRunner()
>>>>>>> dba7a3177cd1db7a9c3996261f222030ce08c89a
        self.db = SessionLocal()
        self._should_exit = False
        self._worker_id = f"worker-{int(time.time() * 1000)}"

        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGTERM, self._handle_shutdown)
        signal.signal(signal.SIGINT, self._handle_shutdown)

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
                # Continue processing, don't exit on error
        
        logger.info("worker_stopped", worker_id=self._worker_id)

    def _process_one_job(self):
        """
        Pop one job and process it with blocking timeout.
        
        Uses Redis BRPOP (blocking right pop) to wait for jobs.
        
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
        try:
            # Block until job available or timeout
            result = self.redis.brpop(self.QUEUE_KEY, timeout=self.TIMEOUT_SECONDS)
            
            if result is None:
                # Timeout, no jobs available
                return
            
            # Result is tuple (key, value)
            _, submission_id_bytes = result
            submission_id = int(submission_id_bytes.decode())
            
            logger.info(
                "job_received",
                submission_id=submission_id,
                worker_id=self._worker_id,
            )
            
            # Process the submission
            self._execute_submission(self.db, submission_id)
            
        except Exception as e:
            logger.error(
                "job_processing_error",
                error=str(e),
                worker_id=self._worker_id,
            )

    def _execute_submission(
        self,
        db: Session,
        submission_id: int,
    ) -> None:
        """
        Execute all test cases for a submission.
        
        Flow:
        1. Load submission + problem
        2. Mark as RUNNING
        3. For each test case:
           - Run code
           - Evaluate against expected output
           - Save result
        4. Aggregate verdicts
        5. Mark as COMPLETED with final verdict
        """
        try:
            # Load submission
            submission = SubmissionService.get_submission(db, submission_id)
            if not submission:
                logger.error(
                    "submission_not_found",
                    submission_id=submission_id,
                )
                return
            
            # Load problem
            problem = ProblemService.get_problem(db, submission.problem_id)
            if not problem:
                logger.error(
                    "problem_not_found",
                    problem_id=submission.problem_id,
                    submission_id=submission_id,
                )
                SubmissionService.mark_failed(
                    db,
                    submission_id,
                    "Problem not found",
                )
                return
            
            # Mark as RUNNING
            SubmissionService.mark_running(db, submission_id)
            
            # Get test cases
            test_cases = ProblemService.get_test_cases(db, problem.id)
            
            if not test_cases:
                logger.error(
                    "no_test_cases",
                    problem_id=problem.id,
                    submission_id=submission_id,
                )
                SubmissionService.mark_failed(
                    db,
                    submission_id,
                    "No test cases defined",
                )
                return
            
            # Execute each test case
            verdicts = []
            total_time_ms = 0
            max_memory_kb = 0
            
            for test_case in test_cases:
                try:
                    # Execute code
                    exec_result = self.runner.execute(
                        language=submission.language,
                        code=submission.source_code,
                        stdin=test_case.input,
                        time_limit_ms=problem.time_limit_ms,
                        memory_limit_mb=problem.memory_limit_mb,
                    )
                    
                    # Evaluate verdict
                    verdict = JudgeService.evaluate(
                        exec_result,
                        test_case.expected_output,
                    )
                    verdicts.append(verdict)
                    
                    # Track metrics
                    total_time_ms += exec_result.time_ms
                    max_memory_kb = max(max_memory_kb, exec_result.memory_kb)
                    
                    # Save result
                    SubmissionService.save_result(
                        db,
                        submission_id,
                        test_case.id,
                        verdict.value,
                        stdout=exec_result.stdout,
                        stderr=exec_result.stderr,
                        exit_code=exec_result.exit_code,
                        time_ms=exec_result.time_ms,
                        memory_kb=exec_result.memory_kb,
                    )
                    
                    logger.info(
                        "test_case_executed",
                        submission_id=submission_id,
                        test_case_id=test_case.id,
                        verdict=verdict.value,
                        time_ms=exec_result.time_ms,
                    )
                    
                    # Stop after first failure (optional: can run all and report)
                    if verdict.value != "ACCEPTED":
                        break
                    
                except Exception as e:
                    logger.error(
                        "test_case_execution_error",
                        submission_id=submission_id,
                        test_case_id=test_case.id,
                        error=str(e),
                    )
                    verdicts.append("INTERNAL_ERROR")
                    break
            
            # Aggregate verdicts
            final_verdict = JudgeService.aggregate_verdicts(verdicts)
            
            # Mark as COMPLETED
            SubmissionService.mark_completed(
                db,
                submission_id,
                final_verdict.value,
                total_time_ms,
                max_memory_kb,
            )
            
            logger.info(
                "submission_executed",
                submission_id=submission_id,
                verdict=final_verdict.value,
                total_time_ms=total_time_ms,
                max_memory_kb=max_memory_kb,
            )
            
        except Exception as e:
            logger.error(
                "execution_failed",
                submission_id=submission_id,
                error=str(e),
            )
            try:
                SubmissionService.mark_failed(db, submission_id, str(e))
            except Exception as e2:
                logger.error("failed_to_mark_submission_failed", error=str(e2))
