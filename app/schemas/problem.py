"""Problem-related schemas."""

from pydantic import BaseModel
from typing import Optional, List


class TestCaseCreate(BaseModel):
    """Create test case."""
    input: str
    expected_output: str
    is_sample: bool = False


class TestCaseResponse(BaseModel):
    """Test case response."""
    id: int
    problem_id: int
    input: str
    expected_output: Optional[str] = None  # Hidden for non-sample
    is_sample: bool
    order_index: int


class ProblemCreate(BaseModel):
    """Create problem."""
    slug: str
    title: str
    description: str
    difficulty: str  # easy | medium | hard
    time_limit_ms: int = 2000
    memory_limit_mb: int = 128
    test_cases: Optional[List[TestCaseCreate]] = None


class ProblemUpdate(BaseModel):
    """Update problem."""
    title: Optional[str] = None
    description: Optional[str] = None
    difficulty: Optional[str] = None
    time_limit_ms: Optional[int] = None
    memory_limit_mb: Optional[int] = None


class ProblemResponse(BaseModel):
    """Problem response (list view)."""
    id: int
    slug: str
    title: str
    difficulty: str
    acceptance_rate: Optional[float] = None


class ProblemDetail(BaseModel):
    """Problem with full details."""
    id: int
    slug: str
    title: str
    description: str
    difficulty: str
    time_limit_ms: int
    memory_limit_mb: int
    test_cases: Optional[List[TestCaseResponse]] = None  # Only samples for public
    created_at: str
    updated_at: str
