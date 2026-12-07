"""Synchronous code execution endpoint."""

<<<<<<< HEAD
from fastapi import APIRouter, HTTPException, Depends
from app.schemas.execution import ExecutionRequest, ExecutionResult
from app.api.dependencies import get_db
from app.core.logging import get_logger
=======
from fastapi import APIRouter, HTTPException, Depends, status

from app.schemas.execution import ExecutionRequest, ExecutionResult
from app.api.dependencies import get_db
from app.core.config import settings
from app.core.logging import get_logger
from app.core.exceptions import InvalidLanguageError, DockerError
from app.runner.docker_runner import DockerRunner
from app.runner.languages import get_language_config
>>>>>>> dba7a3177cd1db7a9c3996261f222030ce08c89a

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
<<<<<<< HEAD
    """
    # TODO: Implement sync execution
    # 1. Validate language
    # 2. Validate code size
    # 3. Run code with limits
    # 4. Return result
    pass
=======
    
    Errors:
    - 400: Invalid language, code too large
    - 413: Payload too large
    - 500: Docker error
    """
    logger.info(
        "run_request_received",
        language=request.language,
        code_size=len(request.code),
    )
    
    # Validate language
    lang_config = get_language_config(request.language)
    if not lang_config:
        logger.error("invalid_language", language=request.language)
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported language: {request.language}",
        )
    
    # Validate code size
    if len(request.code) > settings.max_code_size_bytes:
        logger.error(
            "code_too_large",
            code_size=len(request.code),
            max_size=settings.max_code_size_bytes,
        )
        raise HTTPException(
            status_code=413,
            detail="Code exceeds size limit",
        )
    
    # Set defaults if not provided
    time_limit_ms = request.time_limit_ms or lang_config.default_time_limit_ms
    memory_limit_mb = request.memory_limit_mb or lang_config.default_memory_limit_mb
    stdin = request.stdin or ""
    
    # Execute code
    try:
        runner = DockerRunner()
        result = runner.execute(
            language=request.language,
            code=request.code,
            stdin=stdin,
            time_limit_ms=time_limit_ms,
            memory_limit_mb=memory_limit_mb,
        )
        
        logger.info(
            "run_completed",
            language=request.language,
            verdict=result.verdict.value,
            time_ms=result.time_ms,
            memory_kb=result.memory_kb,
        )
        
        return result
        
    except DockerError as e:
        logger.error("docker_error", error=str(e))
        raise HTTPException(
            status_code=500,
            detail="Code execution failed",
        )
    except Exception as e:
        logger.error("execution_error", error=str(e))
        raise HTTPException(
            status_code=500,
            detail="Internal server error",
        )
>>>>>>> dba7a3177cd1db7a9c3996261f222030ce08c89a
