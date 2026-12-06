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
        # TODO: Implement evaluation logic
        pass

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
