"""Seed database with sample problems."""

from app.db import SessionLocal, engine
from app.db.base import Base
from app.models import Problem, TestCase


def seed_database():
    """Populate database with sample problems."""
    # TODO: Implement seeding
    pass


if __name__ == "__main__":
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    # Seed data
    seed_database()
    
    print("Database seeded successfully!")
