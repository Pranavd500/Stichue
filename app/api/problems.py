"""Problem management endpoints."""

from fastapi import APIRouter, HTTPException, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.services import ProblemService
from app.schemas.problem import ProblemCreate, ProblemDetail, ProblemResponse, TestCaseCreate
from app.core.logging import get_logger

router = APIRouter()
logger = get_logger(__name__)


@router.post("/problems", response_model=ProblemDetail, status_code=status.HTTP_201_CREATED)
def create_problem(problem: ProblemCreate, db: Session = Depends(get_db)):
    """Create a new problem."""
    try:
        db_problem = ProblemService.create_problem(db, problem)
        
        # Add test cases if provided
        test_cases_response = []
        if problem.test_cases:
            for tc_data in problem.test_cases:
                tc = ProblemService.add_test_case(db, db_problem.id, tc_data)
                test_cases_response.append({
                    "id": tc.id,
                    "problem_id": tc.problem_id,
                    "input": tc.input,
                    "expected_output": tc.expected_output,
                    "is_sample": tc.is_sample,
                    "order_index": tc.order_index,
                })
        
        return ProblemDetail(
            id=db_problem.id,
            slug=db_problem.slug,
            title=db_problem.title,
            description=db_problem.description,
            difficulty=db_problem.difficulty,
            time_limit_ms=db_problem.time_limit_ms,
            memory_limit_mb=db_problem.memory_limit_mb,
            test_cases=test_cases_response,
            created_at=db_problem.created_at.isoformat(),
            updated_at=db_problem.updated_at.isoformat(),
        )
    except Exception as e:
        logger.error("problem_creation_failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/problems", response_model=dict)
def list_problems(
    difficulty: str = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """List problems."""
    try:
        problems, total = ProblemService.list_problems(db, difficulty=difficulty, page=page, limit=limit)
        return {
            "problems": [
                {"id": p.id, "slug": p.slug, "title": p.title, "difficulty": p.difficulty}
                for p in problems
            ],
            "total": total,
            "page": page,
        }
    except Exception as e:
        logger.error("list_problems_failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/problems/{problem_id}", response_model=ProblemDetail)
def get_problem(problem_id: int, db: Session = Depends(get_db)):
    """Get problem details."""
    try:
        problem = ProblemService.get_problem(db, problem_id)
        if not problem:
            raise HTTPException(status_code=404, detail="Not found")
        test_cases = ProblemService.get_test_cases(db, problem_id, samples_only=True)
        return ProblemDetail(
            id=problem.id,
            slug=problem.slug,
            title=problem.title,
            description=problem.description,
            difficulty=problem.difficulty,
            time_limit_ms=problem.time_limit_ms,
            memory_limit_mb=problem.memory_limit_mb,
            test_cases=[{"id": tc.id, "problem_id": tc.problem_id, "input": tc.input, "expected_output": tc.expected_output, "is_sample": tc.is_sample, "order_index": tc.order_index} for tc in test_cases],
            created_at=problem.created_at.isoformat(),
            updated_at=problem.updated_at.isoformat(),
        )
    except Exception as e:
        logger.error("get_problem_failed", problem_id=problem_id, error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/problems/{problem_id}/test-cases", status_code=status.HTTP_201_CREATED)
def add_test_cases(problem_id: int, test_cases: list[TestCaseCreate], db: Session = Depends(get_db)):
    """Add test cases."""
    try:
        problem = ProblemService.get_problem(db, problem_id)
        if not problem:
            raise HTTPException(status_code=404, detail="Problem not found")
        created = []
        for tc_data in test_cases:
            result = ProblemService.add_test_case(db, problem_id, tc_data)
            created.append({"id": result.id, "problem_id": result.problem_id, "input": result.input, "expected_output": result.expected_output, "is_sample": result.is_sample, "order_index": result.order_index})
        return {"test_cases": created}
    except Exception as e:
        logger.error("add_test_cases_failed", problem_id=problem_id, error=str(e))
        raise HTTPException(status_code=500, detail=str(e))
