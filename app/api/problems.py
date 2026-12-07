"""Problem management endpoints."""

<<<<<<< HEAD
from fastapi import APIRouter, HTTPException, Depends, Query, status
=======
from fastapi import APIRouter, HTTPException, Depends, Query
>>>>>>> dba7a3177cd1db7a9c3996261f222030ce08c89a
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.services import ProblemService
from app.schemas.problem import ProblemCreate, ProblemDetail, ProblemResponse, TestCaseCreate
from app.core.logging import get_logger
<<<<<<< HEAD
from app.core.exceptions import ProblemNotFoundError
=======
>>>>>>> dba7a3177cd1db7a9c3996261f222030ce08c89a

router = APIRouter()
logger = get_logger(__name__)


<<<<<<< HEAD
@router.post("/problems", response_model=ProblemDetail, status_code=status.HTTP_201_CREATED)
def create_problem(problem: ProblemCreate, db: Session = Depends(get_db)):
    """Create a new problem (admin only)."""
    logger.info("create_problem_request", slug=problem.slug)
    
    try:
        db_problem = ProblemService.create_problem(db, problem)
        
        # Build response
        return ProblemDetail(
            id=db_problem.id,
            slug=db_problem.slug,
            title=db_problem.title,
            description=db_problem.description,
            difficulty=db_problem.difficulty,
            time_limit_ms=db_problem.time_limit_ms,
            memory_limit_mb=db_problem.memory_limit_mb,
            test_cases=[],
            created_at=db_problem.created_at.isoformat(),
            updated_at=db_problem.updated_at.isoformat(),
        )
    except Exception as e:
        logger.error("create_problem_error", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to create problem")
=======
@router.post("/problems", response_model=ProblemDetail)
def create_problem(problem: ProblemCreate, db: Session = Depends(get_db)):
    """Create a new problem (admin only)."""
    # TODO: Implement problem creation
    pass
>>>>>>> dba7a3177cd1db7a9c3996261f222030ce08c89a


@router.get("/problems", response_model=dict)
def list_problems(
    difficulty: str = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
<<<<<<< HEAD
    """List problems with pagination and filtering."""
    logger.info("list_problems_request", difficulty=difficulty, page=page, limit=limit)
    
    try:
        problems, total = ProblemService.list_problems(
            db,
            difficulty=difficulty,
            page=page,
            limit=limit,
        )
        
        return {
            "problems": [
                ProblemResponse(
                    id=p.id,
                    slug=p.slug,
                    title=p.title,
                    difficulty=p.difficulty,
                )
                for p in problems
            ],
            "meta": {
                "page": page,
                "limit": limit,
                "total": total,
                "pages": (total + limit - 1) // limit,
            },
        }
    except Exception as e:
        logger.error("list_problems_error", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to list problems")
=======
    """List problems with pagination."""
    # TODO: Implement list
    pass
>>>>>>> dba7a3177cd1db7a9c3996261f222030ce08c89a


@router.get("/problems/{problem_id}", response_model=ProblemDetail)
def get_problem(problem_id: int, db: Session = Depends(get_db)):
    """Get problem details with sample test cases."""
<<<<<<< HEAD
    logger.info("get_problem_request", problem_id=problem_id)
    
    try:
        problem = ProblemService.get_problem(db, problem_id)
        if not problem:
            raise HTTPException(status_code=404, detail="Problem not found")
        
        # Get sample test cases only
        test_cases = ProblemService.get_test_cases(db, problem_id, samples_only=True)
        
        return ProblemDetail(
            id=problem.id,
            slug=problem.slug,
            title=problem.title,
            description=problem.description,
            difficulty=problem.difficulty,
            time_limit_ms=problem.time_limit_ms,
            memory_limit_mb=problem.memory_limit_mb,
            test_cases=[
                {
                    "id": tc.id,
                    "problem_id": tc.problem_id,
                    "input": tc.input,
                    "expected_output": tc.expected_output,
                    "is_sample": tc.is_sample,
                    "order_index": tc.order_index,
                }
                for tc in test_cases
            ],
            created_at=problem.created_at.isoformat(),
            updated_at=problem.updated_at.isoformat(),
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error("get_problem_error", problem_id=problem_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get problem")


@router.post("/problems/{problem_id}/test-cases", status_code=status.HTTP_201_CREATED)
=======
    # TODO: Implement get
    pass


@router.post("/problems/{problem_id}/test-cases")
>>>>>>> dba7a3177cd1db7a9c3996261f222030ce08c89a
def add_test_cases(
    problem_id: int,
    test_cases: list[TestCaseCreate],
    db: Session = Depends(get_db),
):
    """Bulk add test cases to a problem."""
<<<<<<< HEAD
    logger.info("add_test_cases_request", problem_id=problem_id, count=len(test_cases))
    
    try:
        problem = ProblemService.get_problem(db, problem_id)
        if not problem:
            raise HTTPException(status_code=404, detail="Problem not found")
        
        created = []
        for tc_data in test_cases:
            result = ProblemService.add_test_case(db, problem_id, tc_data)
            created.append({
                "id": result.id,
                "problem_id": result.problem_id,
                "input": result.input,
                "expected_output": result.expected_output,
                "is_sample": result.is_sample,
                "order_index": result.order_index,
            })
        
        logger.info("test_cases_added", problem_id=problem_id, count=len(created))
        return {"test_cases": created}
    except HTTPException:
        raise
    except Exception as e:
        logger.error("add_test_cases_error", problem_id=problem_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to add test cases")
        
        logger.info("test_cases_added", problem_id=problem_id, count=len(created))
        return created
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("add_test_cases_error", problem_id=problem_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to add test cases")
=======
    # TODO: Implement test case addition
    pass
>>>>>>> dba7a3177cd1db7a9c3996261f222030ce08c89a
