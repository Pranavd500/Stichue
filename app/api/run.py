"""Synchronous code execution endpoint."""

from fastapi import APIRouter, HTTPException, Depends
from app.schemas.execution import ExecutionRequest, ExecutionResult
from app.api.dependencies import get_db
from app.core.logging import get_logger

router = APIRouter()
logger = get_logger(__name__)


@router.post("/run", response_model=ExecutionResult)
def run_code(request: ExecutionRequest, db = Depends(get_db)):
    """
    Execute code synchronously.
    
    Quick execution without judge - for testing/tryout.
    
    Returns:
    - stdout, stderr, exit code
    - Execution time and memory usage
    - Verdict (not judged against test cases)
    """
    # TODO: Implement sync execution
    # 1. Validate language
    # 2. Validate code size
    # 3. Run code with limits
    # 4. Return result
    pass
