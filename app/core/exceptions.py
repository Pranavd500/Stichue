"""Custom exception classes for Stichue."""


class StichueException(Exception):
    """Base exception for Stichue."""
    pass


class InvalidLanguageError(StichueException):
    """Raised when an unsupported language is requested."""
    pass


class CodeExecutionError(StichueException):
    """Raised when code execution fails."""
    pass


class DockerError(StichueException):
    """Raised when Docker operations fail."""
    pass


class DatabaseError(StichueException):
    """Raised when database operations fail."""
    pass


class RateLimitError(StichueException):
    """Raised when rate limit is exceeded."""
    pass


class ProblemNotFoundError(StichueException):
    """Raised when a problem is not found."""
    pass


class SubmissionNotFoundError(StichueException):
    """Raised when a submission is not found."""
    pass
