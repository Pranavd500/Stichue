"""Submission and SubmissionResult models."""

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, UniqueConstraint, Index
from sqlalchemy.orm import relationship
from datetime import datetime

from app.db.base import Base


class Submission(Base):
    """Submission model."""
    __tablename__ = "submissions"

    id = Column(Integer, primary_key=True, index=True)
    problem_id = Column(Integer, ForeignKey("problems.id", ondelete="SET NULL"), nullable=True)
    
    language = Column(String(20), nullable=False)
    source_code = Column(Text, nullable=False)
    
    # Lifecycle
    status = Column(String(20), nullable=False, default="QUEUED")  # QUEUED, RUNNING, COMPLETED, FAILED
    verdict = Column(String(30), nullable=True)  # ACCEPTED, WRONG_ANSWER, etc.
    
    # Metrics
    total_time_ms = Column(Integer, nullable=True)
    max_memory_kb = Column(Integer, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    started_at = Column(DateTime, nullable=True)
    finished_at = Column(DateTime, nullable=True)

    # Relationships
    problem = relationship("Problem", back_populates="submissions")
    results = relationship("SubmissionResult", back_populates="submission", cascade="all, delete-orphan")

    # Indices
    __table_args__ = (
        Index('idx_submissions_problem_verdict', 'problem_id', 'verdict'),
        Index('idx_submissions_status', 'status'),
    )


class SubmissionResult(Base):
    """Per-test result model."""
    __tablename__ = "submission_results"

    id = Column(Integer, primary_key=True, index=True)
    submission_id = Column(Integer, ForeignKey("submissions.id", ondelete="CASCADE"), nullable=False)
    test_case_id = Column(Integer, ForeignKey("test_cases.id", ondelete="CASCADE"), nullable=False)
    
    verdict = Column(String(30), nullable=False)
    stdout = Column(Text, nullable=True)
    stderr = Column(Text, nullable=True)
    exit_code = Column(Integer, nullable=True)
    time_ms = Column(Integer, nullable=True)
    memory_kb = Column(Integer, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    submission = relationship("Submission", back_populates="results")
<<<<<<< HEAD
    test_case = relationship("TestCase")
=======
>>>>>>> dba7a3177cd1db7a9c3996261f222030ce08c89a

    # Indices and constraints
    __table_args__ = (
        UniqueConstraint('submission_id', 'test_case_id', name='uq_submission_testcase'),
        Index('idx_results_submission', 'submission_id'),
    )
