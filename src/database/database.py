"""
Database connection and session management for FastAPI

This module handles the SQLAlchemy engine, session factory, and database
initialization for the Vertiport Digital Twin project.
"""

import os
import logging
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.exc import SQLAlchemyError

from .models import Base

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Manages database connections and sessions"""
    
    def __init__(self):
        self.engine = None
        self.async_session_factory = None
        self._initialized = False
    
    async def initialize(self):
        """Initialize database engine and session factory"""
        try:
            # Get database URL from environment
            database_url = os.getenv("DATABASE_URL")
            if not database_url:
                raise ValueError("DATABASE_URL environment variable not set")
            
            # Convert postgres:// to postgresql+asyncpg:// for async support and handle SSL parameters
            if database_url.startswith("postgres://"):
                database_url = database_url.replace("postgres://", "postgresql+asyncpg://", 1)
            elif database_url.startswith("postgresql://"):
                database_url = database_url.replace("postgresql://", "postgresql+asyncpg://", 1)
            
            # Remove SSL parameters that asyncpg doesn't support in URL
            # asyncpg handles SSL differently than psycopg2
            import re
            if "sslmode=" in database_url:
                database_url = re.sub(r'[?&]sslmode=[^&]*', '', database_url)
                database_url = re.sub(r'sslmode=[^&]*[?&]?', '', database_url)
            
            # Create async engine
            self.engine = create_async_engine(
                database_url,
                echo=False,  # Set to True for SQL query logging
                pool_pre_ping=True,
                pool_recycle=300,
            )
            
            # Create session factory
            self.async_session_factory = async_sessionmaker(
                bind=self.engine,
                class_=AsyncSession,
                expire_on_commit=False
            )
            
            # Create tables
            await self.create_tables()
            
            self._initialized = True
            logger.info("Database initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")
            raise
    
    async def create_tables(self):
        """Create database tables if they don't exist"""
        try:
            async with self.engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)
            logger.info("Database tables created successfully")
        except SQLAlchemyError as e:
            logger.error(f"Failed to create database tables: {e}")
            raise
    
    async def get_session(self) -> AsyncGenerator[AsyncSession, None]:
        """Get async database session"""
        if not self._initialized:
            raise RuntimeError("Database not initialized. Call initialize() first.")
        
        async with self.async_session_factory() as session:
            try:
                yield session
            except Exception as e:
                await session.rollback()
                raise e
            finally:
                await session.close()
    
    async def close(self):
        """Close database engine"""
        if self.engine:
            await self.engine.dispose()
            logger.info("Database engine closed")


# Global database manager instance
db_manager = DatabaseManager()


# FastAPI dependency for getting database sessions
async def get_database_session() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency to get database session"""
    async for session in db_manager.get_session():
        yield session


# Convenience functions for database operations
async def get_db_session() -> AsyncSession:
    """Get a database session for direct use"""
    async for session in db_manager.get_session():
        return session


async def init_database():
    """Initialize database - call during app startup"""
    await db_manager.initialize()


async def close_database():
    """Close database - call during app shutdown"""
    await db_manager.close()