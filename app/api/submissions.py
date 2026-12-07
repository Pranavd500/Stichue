"""Submission endpoints."""

from fastapi import APIRouter, HTTPException, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.services import SubmissionService, ProblemService
from app.queue.producer import JobProducer
from app.schemas.execution import SubmissionRequest, SubmissionResponse, SubmissionDetail, TestResultDetail
from app.schemas import SubmissionStatus
from app.core.logging import get_logger
from app.runner.languages import get_language_config
from app.core.config import settings

router = APIRouter()
logger = get_logger(__name__)


@router.post("/submissions", status_code=status.HTTP_202_ACCEPTED, response_model=SubmissionResponse)
def create_submission(request: SubmissionRequest, db: Session = Depends(get_db)):
    """
    Submit solution for judging (async).
    
    Returns 202 Accepted with submission ID and job enqueued.
    """
    logger.info(
        "create_submission_request",
        problem_id=request.problem_id,
        language=request.language,
    )
    
    # Validate problem exists
    problem = ProblemService.get_problem(db, request.problem_id)
    if not problem:
        logger.error("problem_not_found", problem_id=request.problem_id)
        raise HTTPException(status_code=404, detail="Problem not found")
    
    # Validate language
    if not get_language_config(request.language):
        logger.error("invalid_language", language=request.language)
        raise HTTPException(status_code=400, detail="Invalid language")
    
    # Validate code size
    if len(request.code) > settings.max_code_size_bytes:
        logger.error("code_too_large", code_size=len(request.code))
        raise HTTPException(status_code=413, detail="Code exceeds size limit")
    
    try:
        # Create submission
        submission = SubmissionService.create_submission(db, request)
        
        # Enqueue job
        JobProducer.enqueue(submission.id)
        
        logger.info(
            "submission_created_and_enqueued",
            submission_id=submission.id,
            problem_id=request.problem_id,
        )
        
        return SubmissionResponse(
            id=submission.id,
            status=SubmissionStatus(submission.status),
            created_at=submission.created_at.isoformat(),
        )
        
    except Exception as e:
        logger.error("create_submission_error", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to create submission")


@router.get("/submissions/{submission_id}", response_model=SubmissionDetail)
def get_submission(submission_id: int, db: Session = Depends(get_db)):
    """
    Get submission status and results.
    
    If completed, includes per-test results.
    Hidden test results are not shown.
    """
    logger.info("get_submission_request", submission_id=submission_id)
    
    try:
        submission = SubmissionService.get_submission(db, submission_id)
        if not submission:
            raise HTTPException(status_code=404, detail="Submission not found")
        
        # Build response
        response = SubmissionDetail(
            id=submission.id,
            problem_id=submission.problem_id,
            language=submission.language,
            status=submission.status,
            verdict=submission.verdict,
            total_time_ms=submission.total_time_ms,
            max_memory_kb=submission.max_memory_kb,
            created_at=submission.created_at.isoformat(),
            started_at=submission.started_at.isoformat() if submission.started_at else None,
            finished_at=submission.finished_at.isoformat() if submission.finished_at else None,
        )
        
        # Add results if completed
        if submission.status == SubmissionStatus.COMPLETED.value and submission.results:
            response.results = []
            for result in submission.results:
                # Get test case to check if sample
                test_case = result.__dict__.get('test_case')
                is_sample = False
                if hasattr(result, 'test_case') and result.test_case:
                    is_sample = result.test_case.is_sample
                
                # Only include stdout/stderr for sample tests
                detail = TestResultDetail(
                    test_case_id=result.test_case_id,
                    is_sample=is_sample,
                    verdict=result.verdict,
                    time_ms=result.time_ms,
                    memory_kb=result.memory_kb,
                    stdout=result.stdout if is_sample else None,
                    stderr=result.stderr if is_sample else None,
                )
                response.results.append(detail)
        
        logger.info(
            "get_submission_success",
            submission_id=submission_id,
            status=submission.status,
        )
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("get_submission_error", submission_id=submission_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get submission")


@router.get("/submissions", response_model=dict)
def list_submissions(
    problem_id: int = Query(None),
    status: str = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """List submissions with filtering and pagination."""
    logger.info(
        "list_submissions_request",
        problem_id=problem_id,
        status=status,
        page=page,
        limit=limit,
    )
    
    try:
        submissions, total = SubmissionService.list_submissions(
            db,
            problem_id=problem_id,
            status=status,
            page=page,
            limit=limit,
        )
        
        return {
            "submissions": [
                {
                    "id": s.id,
                    "problem_id": s.problem_id,
                    "language": s.language,
                    "status": s.status,
                    "verdict": s.verdict,
                    "total_time_ms": s.total_time_ms,
                    "max_memory_kb": s.max_memory_kb,
                    "created_at": s.created_at.isoformat(),
                    "finished_at": s.finished_at.isoformat() if s.finished_at else None,
                }
                for s in submissions
            ],
            "meta": {
                "page": page,
                "limit": limit,
                "total": total,
                "pages": (total + limit - 1) // limit,
            },
        }
        
    except Exception as e:
        logger.error("list_submissions_error", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to list submissions")
