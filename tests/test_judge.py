"""Tests for judge service."""

import pytest
from app.services.judge_service import JudgeService
from app.schemas import Verdict


class TestNormalizeOutput:
    """Tests for output normalization."""
    
    def test_normalize_simple(self):
        """Normalize simple output."""
        # TODO: Implement test
        pass
    
    def test_normalize_trailing_spaces(self):
        """Strip trailing spaces."""
        # TODO: Implement test
        pass


class TestEvaluate:
    """Tests for verdict evaluation."""
    
    def test_accepted(self):
        """Correct output."""
        # TODO: Implement test
        pass
    
    def test_wrong_answer(self):
        """Incorrect output."""
        # TODO: Implement test
        pass


class TestAggregateVerdicts:
    """Tests for verdict aggregation."""
    
    def test_aggregate_all_accepted(self):
        """All tests pass."""
        # TODO: Implement test
        pass
    
    def test_aggregate_with_error(self):
        """Errors take priority."""
        # TODO: Implement test
        pass
