"""Problem and TestCase models."""

from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, UniqueConstraint, Index
from sqlalchemy.orm import relationship
from datetime import datetime

from app.db.base import Base


class Problem(Base):
    """Problem model."""
    __tablename__ = "problems"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(100), unique=True, nullable=False, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    difficulty = Column(String(20), nullable=False)  # easy, medium, hard
    time_limit_ms = Column(Integer, default=2000)
    memory_limit_mb = Column(Integer, default=128)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    test_cases = relationship("TestCase", back_populates="problem", cascade="all, delete-orphan")
    submissions = relationship("Submission", back_populates="problem", cascade="all, delete-orphan")

    # Indices
    __table_args__ = (
        Index('idx_problems_difficulty', 'difficulty'),
    )


class TestCase(Base):
    """Test case model."""
    __tablename__ = "test_cases"

    id = Column(Integer, primary_key=True, index=True)
    problem_id = Column(Integer, ForeignKey("problems.id", ondelete="CASCADE"), nullable=False)
    
    input = Column(Text, nullable=False)
    expected_output = Column(Text, nullable=False)
    is_sample = Column(Boolean, default=False)
    order_index = Column(Integer, nullable=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    problem = relationship("Problem", back_populates="test_cases")

    # Indices and constraints
    __table_args__ = (
        UniqueConstraint('problem_id', 'order_index', name='uq_problem_order'),
        Index('idx_test_cases_problem', 'problem_id'),
    )
