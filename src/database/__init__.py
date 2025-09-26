"""
Database package for Vertiport Digital Twin

This package provides database models and connection management
for the PostgreSQL database integration.
"""

from .models import (
    Base,
    Aircraft,
    Passenger,
    VertiportFacility,
    OperationalMetrics,
    AircraftStateHistory,
    PassengerStateHistory,
    SimulationScenario,
)

from .database import (
    db_manager,
    get_database_session,
    get_db_session,
    init_database,
    close_database,
    DatabaseManager,
)

__all__ = [
    # Models
    "Base",
    "Aircraft",
    "Passenger", 
    "VertiportFacility",
    "OperationalMetrics",
    "AircraftStateHistory",
    "PassengerStateHistory",
    "SimulationScenario",
    
    # Database management
    "db_manager",
    "get_database_session",
    "get_db_session", 
    "init_database",
    "close_database",
    "DatabaseManager",
]