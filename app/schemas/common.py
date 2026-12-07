"""Common Pydantic schemas."""

from pydantic import BaseModel
from typing import TypeVar, Generic, List


T = TypeVar('T')


class PaginationMeta(BaseModel):
    """Pagination metadata."""
    page: int
    limit: int
    total: int
    pages: int


class PaginatedResponse(BaseModel, Generic[T]):
    """Generic paginated response wrapper."""
    data: List[T]
    meta: PaginationMeta


class ErrorResponse(BaseModel):
    """Error response."""
    error: str
    detail: str = None
    status_code: int
