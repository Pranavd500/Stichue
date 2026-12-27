"""Submission endpoints."""

from fastapi import APIRouter, HTTPException, Depends, Query, status
from sqlalchemy.orm import Session
import traceback

from app.api.dependencies import get_db
from app.services import SubmissionService, ProblemService
from app.queue.producer import JobProducer
from app.schemas.execution import SubmissionRequest, SubmissionResponse, SubmissionDetail, TestResultDetail
from app.schemas import SubmissionStatus
from app.core.logging import get_logger
from app.core.exceptions import ProblemNotFoundError, SubmissionNotFoundError

router = APIRouter()
logger = get_logger(__name__)


@router.post("/submissions", status_code=status.HTTP_202_ACCEPTED, response_model=SubmissionResponse)
def create_submission(request: SubmissionRequest, db: Session = Depends(get_db)):
    """
    Submit solution for judging (async).
    
    Returns 202 Accepted with submission ID and job enqueued.
    """
    try:
        # 1. Validate problem exists
        problem = ProblemService.get_problem(db, request.problem_id)
        if not problem:
            raise HTTPException(status_code=404, detail=f"Problem {request.problem_id} not found")
        
        # 2. Validate language (simple check)
        valid_languages = {"python", "java", "cpp", "javascript", "c"}
        if request.language.lower() not in valid_languages:
            raise HTTPException(status_code=400, detail=f"Unsupported language: {request.language}")
        
        # 3. Validate code size
        max_code_size = 65536  # 64 KB
        if len(request.code) > max_code_size:
            raise HTTPException(status_code=400, detail="Code size exceeds limit")
        
        # 4. Create submission with QUEUED status
        submission = SubmissionService.create_submission(db, request)
        logger.info("submission_created", submission_id=submission.id, problem_id=request.problem_id)
        
        # 5. Enqueue job to Redis (non-blocking, log errors but don't fail)
        try:
            producer = JobProducer()
            producer.enqueue_job(submission.id)
            logger.info("job_enqueued", submission_id=submission.id)
        except Exception as e:
            logger.warning("job_enqueue_failed", submission_id=submission.id, error=str(e))
            # Even if Redis fails, we still return success since submission was created
            # Workers may need to poll database for jobs instead
        
        # 6. Return 202 with submission ID
        return SubmissionResponse(
            id=submission.id,
            status=SubmissionStatus.QUEUED,
            created_at=submission.created_at.isoformat(),
        )
    except HTTPException:
        raise
    except Exception as e:
        error_msg = str(e)
        tb = traceback.format_exc()
        logger.error("submission_creation_failed", error=error_msg, traceback=tb)
        raise HTTPException(status_code=500, detail=f"Failed to create submission: {error_msg}")


@router.get("/submissions/{submission_id}", response_model=SubmissionDetail)
def get_submission(submission_id: int, db: Session = Depends(get_db)):
    """
    Get submission status and results.
    
    If completed, includes per-test results.
    Hidden test results are not shown.
    """
    try:
        submission = SubmissionService.get_submission(db, submission_id)
        if not submission:
            raise HTTPException(status_code=404, detail=f"Submission {submission_id} not found")
        
        # Build test results list (only for sample tests)
        test_results = []
        if submission.results:
            for result in submission.results:
                # Check if it's a sample test
                test_case = result.test_case
                if test_case and test_case.is_sample:
                    test_results.append(
                        TestResultDetail(
                            test_case_id=result.test_case_id,
                            is_sample=True,
                            verdict=result.verdict,
                            time_ms=result.time_ms,
                            memory_kb=result.memory_kb,
                            stdout=result.stdout,
                            stderr=result.stderr,
                        )
                    )
        
        return SubmissionDetail(
            id=submission.id,
            problem_id=submission.problem_id,
            language=submission.language,
            status=SubmissionStatus(submission.status),
            verdict=submission.verdict,
            total_time_ms=submission.total_time_ms,
            max_memory_kb=submission.max_memory_kb,
            results=test_results if test_results else None,
            created_at=submission.created_at.isoformat(),
            started_at=submission.started_at.isoformat() if submission.started_at else None,
            finished_at=submission.finished_at.isoformat() if submission.finished_at else None,
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error("get_submission_failed", submission_id=submission_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to retrieve submission")


@router.get("/submissions", response_model=dict)
def list_submissions(
    problem_id: int = Query(None),
    status_filter: str = Query(None, alias="status"),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """List submissions with filtering."""
    try:
        submissions, total = SubmissionService.list_submissions(
            db,
            problem_id=problem_id,
            status=status_filter,
            page=page,
            limit=limit,
        )
        
        return {
            "data": [
                {
                    "id": s.id,
                    "problem_id": s.problem_id,
                    "language": s.language,
                    "status": s.status,
                    "verdict": s.verdict,
                    "created_at": s.created_at.isoformat(),
                }
                for s in submissions
            ],
            "total": total,
            "page": page,
            "limit": limit,
        }
    except Exception as e:
        logger.error("list_submissions_failed", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to list submissions")
