"""Judge service for evaluating submissions."""

from typing import List
from app.runner.base import ExecutionResult
from app.schemas import Verdict
from app.core.logging import get_logger

logger = get_logger(__name__)


class JudgeService:
    """Evaluate execution results against test cases."""

    @staticmethod
    def normalize_output(output: str) -> str:
        """
        Normalize output for comparison.
        
        - Trim whitespace
        - Strip trailing spaces from each line
        """
        return '\n'.join(
            line.rstrip() 
            for line in output.strip().splitlines()
        )

    @staticmethod
    def evaluate(
        result: ExecutionResult,
        expected_output: str,
    ) -> Verdict:
        """
        Compare execution result with expected output.
        
        Priority:
        1. Compilation/runtime errors
        2. Time/memory limits
        3. Output comparison
        """
        # Check for compile errors first (exit code != 0 and stderr contains compile error)
        if result.verdict == Verdict.COMPILE_ERROR:
            return Verdict.COMPILE_ERROR
        
        # Check for time limit exceeded
        if result.timed_out or result.verdict == Verdict.TIME_LIMIT_EXCEEDED:
            return Verdict.TIME_LIMIT_EXCEEDED
        
        # Check for memory limit exceeded
        if result.oom_killed or result.verdict == Verdict.MEMORY_LIMIT_EXCEEDED:
            return Verdict.MEMORY_LIMIT_EXCEEDED
        
        # Check for runtime errors (exit code != 0)
        if result.exit_code != 0:
            return Verdict.RUNTIME_ERROR
        
        # Compare normalized output
        actual = JudgeService.normalize_output(result.stdout)
        expected = JudgeService.normalize_output(expected_output)
        
        if actual == expected:
            return Verdict.ACCEPTED
        else:
            return Verdict.WRONG_ANSWER

    @staticmethod
    def aggregate_verdicts(verdicts: List[Verdict]) -> Verdict:
        """
        Aggregate verdicts from multiple test cases.
        
        Returns the most severe verdict.
        """
        priority = [
            Verdict.COMPILE_ERROR,
            Verdict.RUNTIME_ERROR,
            Verdict.TIME_LIMIT_EXCEEDED,
            Verdict.MEMORY_LIMIT_EXCEEDED,
            Verdict.WRONG_ANSWER,
            Verdict.ACCEPTED,
        ]
        
        for verdict in priority:
            if verdict in verdicts:
                return verdict
        
        return Verdict.ACCEPTED
