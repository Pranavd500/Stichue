"""Problem management service."""

from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import List, Optional

from app.models import Problem, TestCase
from app.schemas.problem import ProblemCreate, ProblemUpdate, TestCaseCreate
from app.core.logging import get_logger
from app.core.exceptions import ProblemNotFoundError

logger = get_logger(__name__)


class ProblemService:
    """Service for problem CRUD operations."""

    @staticmethod
    def create_problem(db: Session, problem: ProblemCreate) -> Problem:
        """Create a new problem."""
        db_problem = Problem(
            slug=problem.slug,
            title=problem.title,
            description=problem.description,
            difficulty=problem.difficulty,
            time_limit_ms=problem.time_limit_ms,
            memory_limit_mb=problem.memory_limit_mb,
        )
        db.add(db_problem)
        db.commit()
        db.refresh(db_problem)
        
        logger.info("problem_created", problem_id=db_problem.id, slug=problem.slug)
        return db_problem

    @staticmethod
    def get_problem(db: Session, problem_id: int) -> Optional[Problem]:
        """Get problem by ID."""
        return db.query(Problem).filter(Problem.id == problem_id).first()

    @staticmethod
    def get_problem_by_slug(db: Session, slug: str) -> Optional[Problem]:
        """Get problem by slug."""
        return db.query(Problem).filter(Problem.slug == slug).first()

    @staticmethod
    def list_problems(
        db: Session,
        difficulty: Optional[str] = None,
        page: int = 1,
        limit: int = 20,
    ) -> tuple[List[Problem], int]:
        """List problems with pagination and filtering."""
        query = db.query(Problem)
        
        if difficulty:
            query = query.filter(Problem.difficulty == difficulty)
        
        # Get total count
        total = query.count()
        
        # Apply pagination
        offset = (page - 1) * limit
        problems = query.order_by(desc(Problem.created_at)).offset(offset).limit(limit).all()
        
        return problems, total

    @staticmethod
    def update_problem(
        db: Session,
        problem_id: int,
        updates: ProblemUpdate,
    ) -> Optional[Problem]:
        """Update problem fields."""
        problem = ProblemService.get_problem(db, problem_id)
        if not problem:
            raise ProblemNotFoundError(f"Problem {problem_id} not found")
        
        # Update only provided fields
        if updates.title is not None:
            problem.title = updates.title
        if updates.description is not None:
            problem.description = updates.description
        if updates.difficulty is not None:
            problem.difficulty = updates.difficulty
        if updates.time_limit_ms is not None:
            problem.time_limit_ms = updates.time_limit_ms
        if updates.memory_limit_mb is not None:
            problem.memory_limit_mb = updates.memory_limit_mb
        
        db.commit()
        db.refresh(problem)
        
        logger.info("problem_updated", problem_id=problem_id)
        return problem

    @staticmethod
    def delete_problem(db: Session, problem_id: int) -> bool:
        """Delete problem."""
        problem = ProblemService.get_problem(db, problem_id)
        if not problem:
            raise ProblemNotFoundError(f"Problem {problem_id} not found")
        
        db.delete(problem)
        db.commit()
        
        logger.info("problem_deleted", problem_id=problem_id)
        return True

    @staticmethod
    def add_test_case(
        db: Session,
        problem_id: int,
        test_case: TestCaseCreate,
    ) -> TestCase:
        """Add test case to problem."""
        problem = ProblemService.get_problem(db, problem_id)
        if not problem:
            raise ProblemNotFoundError(f"Problem {problem_id} not found")
        
        # Get next order index
        max_order = db.query(TestCase).filter(
            TestCase.problem_id == problem_id
        ).with_entities(TestCase.order_index).order_by(desc(TestCase.order_index)).first()
        
        order_index = (max_order[0] if max_order else 0) + 1
        
        db_test_case = TestCase(
            problem_id=problem_id,
            input=test_case.input,
            expected_output=test_case.expected_output,
            is_sample=test_case.is_sample,
            order_index=order_index,
        )
        db.add(db_test_case)
        db.commit()
        db.refresh(db_test_case)
        
        logger.info(
            "test_case_added",
            problem_id=problem_id,
            test_case_id=db_test_case.id,
            is_sample=test_case.is_sample,
        )
        return db_test_case

    @staticmethod
    def get_test_cases(
        db: Session,
        problem_id: int,
        samples_only: bool = False,
    ) -> List[TestCase]:
        """Get test cases for a problem."""
        query = db.query(TestCase).filter(TestCase.problem_id == problem_id)
        
        if samples_only:
            query = query.filter(TestCase.is_sample == True)
        
        return query.order_by(TestCase.order_index).all()
