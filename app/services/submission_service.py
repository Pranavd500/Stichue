"""Submission management service."""

from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import List, Optional
from datetime import datetime, timedelta

from app.models import Submission, SubmissionResult
from app.schemas.execution import SubmissionRequest
from app.schemas import SubmissionStatus
from app.core.logging import get_logger
from app.core.exceptions import SubmissionNotFoundError, ProblemNotFoundError

logger = get_logger(__name__)


class SubmissionService:
    """Service for submission lifecycle."""

    @staticmethod
    def create_submission(
        db: Session,
        submission: SubmissionRequest,
    ) -> Submission:
        """
        Create a new submission.
        
        Status: QUEUED
        """
        db_submission = Submission(
            problem_id=submission.problem_id,
            language=submission.language,
            source_code=submission.code,
            status=SubmissionStatus.QUEUED.value,
        )
        db.add(db_submission)
        db.commit()
        db.refresh(db_submission)
        
        logger.info(
            "submission_created",
            submission_id=db_submission.id,
            problem_id=submission.problem_id,
            language=submission.language,
        )
        return db_submission

    @staticmethod
    def get_submission(db: Session, submission_id: int) -> Optional[Submission]:
        """Get submission by ID."""
        return db.query(Submission).filter(Submission.id == submission_id).first()

    @staticmethod
    def list_submissions(
        db: Session,
        problem_id: Optional[int] = None,
        status: Optional[str] = None,
        page: int = 1,
        limit: int = 20,
    ) -> tuple[List[Submission], int]:
        """List submissions with filtering."""
        query = db.query(Submission)
        
        if problem_id is not None:
            query = query.filter(Submission.problem_id == problem_id)
        
        if status:
            query = query.filter(Submission.status == status)
        
        # Get total count
        total = query.count()
        
        # Apply pagination
        offset = (page - 1) * limit
        submissions = query.order_by(desc(Submission.created_at)).offset(offset).limit(limit).all()
        
        return submissions, total

    @staticmethod
    def update_status(
        db: Session,
        submission_id: int,
        status: SubmissionStatus,
        verdict: Optional[str] = None,
        error: Optional[str] = None,
    ) -> Submission:
        """Update submission status."""
        submission = SubmissionService.get_submission(db, submission_id)
        if not submission:
            raise SubmissionNotFoundError(f"Submission {submission_id} not found")
        
        submission.status = status.value
        
        if verdict:
            submission.verdict = verdict
        
        if status == SubmissionStatus.RUNNING:
            submission.started_at = datetime.utcnow()
        elif status in [SubmissionStatus.COMPLETED, SubmissionStatus.FAILED]:
            submission.finished_at = datetime.utcnow()
        
        db.commit()
        db.refresh(submission)
        
        logger.info(
            "submission_status_updated",
            submission_id=submission_id,
            status=status.value,
            verdict=verdict,
        )
        return submission

    @staticmethod
    def mark_running(db: Session, submission_id: int) -> Submission:
        """Mark submission as running."""
        return SubmissionService.update_status(
            db,
            submission_id,
            SubmissionStatus.RUNNING,
        )

    @staticmethod
    def mark_completed(
        db: Session,
        submission_id: int,
        verdict: str,
        total_time_ms: int,
        max_memory_kb: int,
    ) -> Submission:
        """Mark submission as completed."""
        submission = SubmissionService.get_submission(db, submission_id)
        if not submission:
            raise SubmissionNotFoundError(f"Submission {submission_id} not found")
        
        submission.status = SubmissionStatus.COMPLETED.value
        submission.verdict = verdict
        submission.total_time_ms = total_time_ms
        submission.max_memory_kb = max_memory_kb
        submission.finished_at = datetime.utcnow()
        
        db.commit()
        db.refresh(submission)
        
        logger.info(
            "submission_completed",
            submission_id=submission_id,
            verdict=verdict,
            total_time_ms=total_time_ms,
            max_memory_kb=max_memory_kb,
        )
        return submission

    @staticmethod
    def mark_failed(
        db: Session,
        submission_id: int,
        error: str,
    ) -> Submission:
        """Mark submission as failed."""
        submission = SubmissionService.get_submission(db, submission_id)
        if not submission:
            raise SubmissionNotFoundError(f"Submission {submission_id} not found")
        
        submission.status = SubmissionStatus.FAILED.value
        submission.finished_at = datetime.utcnow()
        
        db.commit()
        db.refresh(submission)
        
        logger.info(
            "submission_failed",
            submission_id=submission_id,
            error=error,
        )
        return submission

    @staticmethod
    def save_result(
        db: Session,
        submission_id: int,
        test_case_id: int,
        verdict: str,
        stdout: str = "",
        stderr: str = "",
        exit_code: int = 0,
        time_ms: int = 0,
        memory_kb: int = 0,
    ) -> SubmissionResult:
        """Save per-test result."""
        db_result = SubmissionResult(
            submission_id=submission_id,
            test_case_id=test_case_id,
            verdict=verdict,
            stdout=stdout,
            stderr=stderr,
            exit_code=exit_code,
            time_ms=time_ms,
            memory_kb=memory_kb,
        )
        db.add(db_result)
        db.commit()
        db.refresh(db_result)
        
        logger.info(
            "submission_result_saved",
            submission_id=submission_id,
            test_case_id=test_case_id,
            verdict=verdict,
            time_ms=time_ms,
            memory_kb=memory_kb,
        )
        return db_result

    @staticmethod
    def recover_stuck_jobs(db: Session, timeout_minutes: int = 10) -> int:
        """
        Recover stuck jobs running for too long.
        
        Returns count of recovered jobs.
        """
        cutoff_time = datetime.utcnow() - timedelta(minutes=timeout_minutes)
        
        stuck_submissions = db.query(Submission).filter(
            Submission.status == SubmissionStatus.RUNNING.value,
            Submission.updated_at < cutoff_time,
        ).all()
        
        count = 0
        for submission in stuck_submissions:
            submission.status = SubmissionStatus.QUEUED.value
            count += 1
            logger.info(
                "stuck_job_recovered",
                submission_id=submission.id,
                timeout_minutes=timeout_minutes,
            )
        
        if count > 0:
            db.commit()
        
        return count
