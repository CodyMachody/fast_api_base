"""
Database configuration and session management.

This module provides:
- SQLAlchemy engine configuration
- Session management
- Database dependency injection
- Connection pooling
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import QueuePool

from app.core.config import settings

# Create SQLAlchemy engine with connection pooling
engine = create_engine(
    settings.database_url,
    poolclass=QueuePool,
    pool_size=10,  # Number of connections to maintain in pool
    max_overflow=20,  # Additional connections beyond pool_size
    pool_pre_ping=True,  # Verify connections before use
    pool_recycle=3600,  # Recycle connections after 1 hour
    echo=settings.debug,  # Log SQL queries in debug mode
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create declarative base for models
Base = declarative_base()


def get_db():
    """
    Database dependency for FastAPI.
    
    Provides a database session that is automatically closed after use.
    This ensures proper connection management and prevents connection leaks.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_test_db():
    """
    Test database dependency.
    
    Uses a separate test database for isolated testing.
    """
    if not settings.database_url_test:
        raise ValueError("Test database URL not configured")
    
    test_engine = create_engine(
        settings.database_url_test,
        poolclass=QueuePool,
        pool_size=5,
        max_overflow=10,
        pool_pre_ping=True,
        pool_recycle=3600,
        echo=False,
    )
    
    TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()