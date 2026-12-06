"""Execution-related schemas."""

from pydantic import BaseModel, Field
from typing import Optional
from app.schemas import Verdict, SubmissionStatus


class ExecutionRequest(BaseModel):
    """Request for /run endpoint."""
    language: str
    code: str
    stdin: str = ""
    time_limit_ms: Optional[int] = None
    memory_limit_mb: Optional[int] = None


class ExecutionResult(BaseModel):
    """Result of code execution."""
    stdout: str
    stderr: str
    exit_code: int
    time_ms: int
    memory_kb: int
    verdict: Verdict
    timed_out: bool = False
    oom_killed: bool = False


class SubmissionRequest(BaseModel):
    """Request for POST /submissions."""
    problem_id: int
    language: str
    code: str


class SubmissionResponse(BaseModel):
    """Response for submission creation."""
    id: int
    status: SubmissionStatus
    created_at: str


class TestResultDetail(BaseModel):
    """Per-test result detail."""
    test_case_id: int
    is_sample: bool
    verdict: Verdict
    time_ms: Optional[int] = None
    memory_kb: Optional[int] = None
    stdout: Optional[str] = None  # Only for sample tests
    stderr: Optional[str] = None


class SubmissionDetail(BaseModel):
    """Full submission details."""
    id: int
    problem_id: int
    language: str
    status: SubmissionStatus
    verdict: Optional[Verdict] = None
    total_time_ms: Optional[int] = None
    max_memory_kb: Optional[int] = None
    results: Optional[list[TestResultDetail]] = None
    created_at: str
    started_at: Optional[str] = None
    finished_at: Optional[str] = None
