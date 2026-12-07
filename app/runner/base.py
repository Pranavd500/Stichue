"""Abstract base for code runners."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional
from app.schemas import Verdict


@dataclass
class ExecutionResult:
    """Result of code execution."""
    stdout: str
    stderr: str
    exit_code: int
    time_ms: int
    memory_kb: int
    verdict: Verdict
    timed_out: bool = False
    oom_killed: bool = False


class Runner(ABC):
    """Abstract runner interface."""

    @abstractmethod
    def execute(
        self,
        language: str,
        code: str,
        stdin: str = "",
        time_limit_ms: int = 2000,
        memory_limit_mb: int = 128,
    ) -> ExecutionResult:
        """
        Execute code in an isolated environment.
        
        Args:
            language: Language ID (python, cpp, javascript)
            code: Source code to execute
            stdin: Standard input
            time_limit_ms: Execution time limit in milliseconds
            memory_limit_mb: Memory limit in megabytes
            
        Returns:
            ExecutionResult with output and verdict
        """
        pass

    @abstractmethod
    def health_check(self) -> bool:
        """Check if runner is healthy."""
        pass
