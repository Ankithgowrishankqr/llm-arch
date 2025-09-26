"""
Database models for the Vertiport Digital Twin

These models represent the core entities in the vertiport simulation:
aircraft, passengers, facilities, and operational metrics.
"""

from datetime import datetime
from typing import Optional
from sqlalchemy import String, Integer, Float, DateTime, Boolean, JSON, ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Base class for all database models"""
    pass


class Aircraft(Base):
    """Aircraft entity model"""
    __tablename__ = "aircraft"
    
    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    registration: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    model: Mapped[str] = mapped_column(String(50), nullable=False)
    
    # Current state
    current_state: Mapped[str] = mapped_column(String(20), nullable=False)
    battery_level: Mapped[float] = mapped_column(Float, nullable=False)
    passenger_count: Mapped[int] = mapped_column(Integer, default=0)
    
    # Location and assignment
    current_pad_id: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    destination: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    passengers: Mapped[list["Passenger"]] = relationship("Passenger", back_populates="aircraft")
    state_history: Mapped[list["AircraftStateHistory"]] = relationship("AircraftStateHistory", back_populates="aircraft")


class Passenger(Base):
    """Passenger entity model"""
    __tablename__ = "passengers"
    
    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    
    # Current state and location
    current_state: Mapped[str] = mapped_column(String(20), nullable=False)
    destination: Mapped[str] = mapped_column(String(100), nullable=False)
    security_clearance: Mapped[bool] = mapped_column(Boolean, default=False)
    
    # Aircraft assignment
    aircraft_id: Mapped[Optional[str]] = mapped_column(String(50), ForeignKey("aircraft.id"), nullable=True)
    
    # Timestamps
    arrived_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    security_cleared_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    boarded_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    
    # Relationships
    aircraft: Mapped[Optional["Aircraft"]] = relationship("Aircraft", back_populates="passengers")
    state_history: Mapped[list["PassengerStateHistory"]] = relationship("PassengerStateHistory", back_populates="passenger")


class VertiportFacility(Base):
    """Vertiport facility and infrastructure model"""
    __tablename__ = "facilities"
    
    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    facility_type: Mapped[str] = mapped_column(String(20), nullable=False)  # landing, charging, parking
    
    # Status and capacity
    is_occupied: Mapped[bool] = mapped_column(Boolean, default=False)
    occupied_by: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)  # aircraft_id
    max_capacity: Mapped[int] = mapped_column(Integer, default=1)
    
    # Technical specifications
    power_rating: Mapped[Optional[float]] = mapped_column(Float, nullable=True)  # kW for charging stations
    coordinates_x: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    coordinates_y: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class OperationalMetrics(Base):
    """Operational metrics and KPIs model"""
    __tablename__ = "operational_metrics"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    # Aircraft metrics
    total_aircraft: Mapped[int] = mapped_column(Integer, default=0)
    aircraft_in_charging: Mapped[int] = mapped_column(Integer, default=0)
    aircraft_boarding: Mapped[int] = mapped_column(Integer, default=0)
    avg_turnaround_time: Mapped[float] = mapped_column(Float, default=0.0)
    
    # Passenger metrics
    total_passengers: Mapped[int] = mapped_column(Integer, default=0)
    passengers_in_security: Mapped[int] = mapped_column(Integer, default=0)
    avg_wait_time: Mapped[float] = mapped_column(Float, default=0.0)
    security_queue_length: Mapped[int] = mapped_column(Integer, default=0)
    
    # Facility utilization
    landing_pad_utilization: Mapped[float] = mapped_column(Float, default=0.0)
    charging_pad_utilization: Mapped[float] = mapped_column(Float, default=0.0)
    parking_pad_utilization: Mapped[float] = mapped_column(Float, default=0.0)
    
    # Overall performance
    operational_efficiency: Mapped[float] = mapped_column(Float, default=0.0)
    throughput_operations_per_hour: Mapped[float] = mapped_column(Float, default=0.0)


class AircraftStateHistory(Base):
    """Historical record of aircraft state changes"""
    __tablename__ = "aircraft_state_history"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    aircraft_id: Mapped[str] = mapped_column(String(50), ForeignKey("aircraft.id"), nullable=False)
    
    # State transition details
    previous_state: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    new_state: Mapped[str] = mapped_column(String(20), nullable=False)
    transition_reason: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    
    # Context data
    battery_level: Mapped[float] = mapped_column(Float, nullable=False)
    pad_assignment: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    
    # Timestamp
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    # Relationships
    aircraft: Mapped["Aircraft"] = relationship("Aircraft", back_populates="state_history")


class PassengerStateHistory(Base):
    """Historical record of passenger state changes"""
    __tablename__ = "passenger_state_history"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    passenger_id: Mapped[str] = mapped_column(String(50), ForeignKey("passengers.id"), nullable=False)
    
    # State transition details
    previous_state: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    new_state: Mapped[str] = mapped_column(String(20), nullable=False)
    
    # Context data
    queue_position: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    wait_time_minutes: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    
    # Timestamp
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    # Relationships
    passenger: Mapped["Passenger"] = relationship("Passenger", back_populates="state_history")


class SimulationScenario(Base):
    """Simulation scenario and results model"""
    __tablename__ = "simulation_scenarios"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    
    # Scenario parameters
    scenario_type: Mapped[str] = mapped_column(String(50), nullable=False)  # delay, capacity, weather, etc.
    parameters: Mapped[dict] = mapped_column(JSON, nullable=False)
    
    # Execution details
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="running")  # running, completed, failed
    
    # Results
    results: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    performance_impact: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    
    # Natural language query that triggered this scenario
    original_query: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)