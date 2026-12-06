"""Submission endpoints."""

from fastapi import APIRouter, HTTPException, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.services import SubmissionService
from app.queue.producer import JobProducer
from app.schemas.execution import SubmissionRequest, SubmissionResponse, SubmissionDetail
from app.core.logging import get_logger

router = APIRouter()
logger = get_logger(__name__)


@router.post("/submissions", status_code=status.HTTP_202_ACCEPTED, response_model=SubmissionResponse)
def create_submission(request: SubmissionRequest, db: Session = Depends(get_db)):
    """
    Submit solution for judging (async).
    
    Returns 202 Accepted with submission ID and job enqueued.
    """
    # TODO: Implement submission creation
    # 1. Validate problem exists
    # 2. Validate language
    # 3. Validate code size
    # 4. Create submission with QUEUED status
    # 5. Enqueue job to Redis
    # 6. Return 202 with submission ID
    pass


@router.get("/submissions/{submission_id}", response_model=SubmissionDetail)
def get_submission(submission_id: int, db: Session = Depends(get_db)):
    """
    Get submission status and results.
    
    If completed, includes per-test results.
    Hidden test results are not shown.
    """
    # TODO: Implement get
    pass


@router.get("/submissions", response_model=dict)
def list_submissions(
    problem_id: int = Query(None),
    status: str = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """List submissions with filtering."""
    # TODO: Implement list
    pass
