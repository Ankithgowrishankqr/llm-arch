"""
Vertiport Digital Twin - Core Data Models

This module defines the core data models for aircraft, passengers, and vertiport
infrastructure components used in the simulation.
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import uuid


class AircraftState(Enum):
    """Aircraft operational states in the vertiport"""
    APPROACHING = "approaching"
    LANDING = "landing"
    LANDED = "landed"
    TAXIING = "taxiing"
    CHARGING = "charging"
    BOARDING = "boarding"
    DEPARTING = "departing"
    DEPARTED = "departed"


class PassengerState(Enum):
    """Passenger flow states through the vertiport"""
    ARRIVED = "arrived"
    SECURITY_CHECK = "security_check"
    WAITING = "waiting"
    BOARDING = "boarding"
    BOARDED = "boarded"
    DEPARTED = "departed"


class PadType(Enum):
    """Types of vertiport pads"""
    LANDING = "landing"
    CHARGING = "charging"
    PARKING = "parking"


@dataclass
class Aircraft:
    """Represents an eVTOL aircraft in the simulation"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    flight_number: str = ""
    state: AircraftState = AircraftState.APPROACHING
    battery_level: float = 85.0  # percentage
    passenger_capacity: int = 4
    current_passengers: int = 0
    arrival_time: Optional[datetime] = None
    departure_time: Optional[datetime] = None
    assigned_pad: Optional[str] = None
    charging_start_time: Optional[datetime] = None
    charging_duration: Optional[timedelta] = None
    
    def __post_init__(self):
        if not self.flight_number:
            self.flight_number = f"EVT{self.id[:6].upper()}"
        if self.arrival_time is None:
            self.arrival_time = datetime.now()
    
    def needs_charging(self) -> bool:
        """Check if aircraft needs charging"""
        return self.battery_level < 30.0
    
    def charging_complete(self) -> bool:
        """Check if charging is complete"""
        if not self.charging_start_time or not self.charging_duration:
            return False
        return datetime.now() >= self.charging_start_time + self.charging_duration
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert aircraft to dictionary for API responses"""
        return {
            "id": self.id,
            "flight_number": self.flight_number,
            "state": self.state.value,
            "battery_level": self.battery_level,
            "passenger_capacity": self.passenger_capacity,
            "current_passengers": self.current_passengers,
            "arrival_time": self.arrival_time.isoformat() if self.arrival_time else None,
            "departure_time": self.departure_time.isoformat() if self.departure_time else None,
            "assigned_pad": self.assigned_pad,
            "needs_charging": self.needs_charging()
        }


@dataclass
class Passenger:
    """Represents a passenger in the vertiport"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    state: PassengerState = PassengerState.ARRIVED
    arrival_time: datetime = field(default_factory=datetime.now)
    flight_number: str = ""
    security_start_time: Optional[datetime] = None
    boarding_time: Optional[datetime] = None
    
    def __post_init__(self):
        if not self.name:
            self.name = f"Passenger-{self.id[:8]}"
    
    def wait_time_security(self) -> Optional[timedelta]:
        """Calculate wait time at security"""
        if self.security_start_time:
            return datetime.now() - self.security_start_time
        return None
    
    def total_wait_time(self) -> timedelta:
        """Calculate total wait time in vertiport"""
        return datetime.now() - self.arrival_time
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert passenger to dictionary for API responses"""
        return {
            "id": self.id,
            "name": self.name,
            "state": self.state.value,
            "arrival_time": self.arrival_time.isoformat(),
            "flight_number": self.flight_number,
            "total_wait_time_minutes": self.total_wait_time().total_seconds() / 60
        }


@dataclass
class VertiportPad:
    """Represents a landing/charging/parking pad"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    pad_type: PadType = PadType.LANDING
    is_occupied: bool = False
    assigned_aircraft: Optional[str] = None
    charging_power: Optional[float] = None  # kW, only for charging pads
    
    def __post_init__(self):
        if not self.name:
            self.name = f"{self.pad_type.value.title()}-Pad-{self.id[:6]}"
        if self.pad_type == PadType.CHARGING and self.charging_power is None:
            self.charging_power = 150.0  # Default 150kW charging
    
    def can_accept_aircraft(self) -> bool:
        """Check if pad can accept an aircraft"""
        return not self.is_occupied
    
    def assign_aircraft(self, aircraft_id: str) -> bool:
        """Assign an aircraft to this pad"""
        if self.can_accept_aircraft():
            self.is_occupied = True
            self.assigned_aircraft = aircraft_id
            return True
        return False
    
    def release_aircraft(self) -> None:
        """Release the aircraft from this pad"""
        self.is_occupied = False
        self.assigned_aircraft = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert pad to dictionary for API responses"""
        return {
            "id": self.id,
            "name": self.name,
            "type": self.pad_type.value,
            "is_occupied": self.is_occupied,
            "assigned_aircraft": self.assigned_aircraft,
            "charging_power": self.charging_power
        }


@dataclass
class VertiportLayout:
    """Represents the complete vertiport layout and configuration"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = "Default Vertiport"
    landing_pads: List[VertiportPad] = field(default_factory=list)
    charging_pads: List[VertiportPad] = field(default_factory=list)
    parking_pads: List[VertiportPad] = field(default_factory=list)
    terminal_capacity: int = 200
    security_checkpoints: int = 2
    
    def __post_init__(self):
        if not self.landing_pads:
            self.landing_pads = [
                VertiportPad(name=f"Landing-{i+1}", pad_type=PadType.LANDING) 
                for i in range(6)
            ]
        if not self.charging_pads:
            self.charging_pads = [
                VertiportPad(name=f"Charging-{i+1}", pad_type=PadType.CHARGING) 
                for i in range(20)
            ]
        if not self.parking_pads:
            self.parking_pads = [
                VertiportPad(name=f"Parking-{i+1}", pad_type=PadType.PARKING) 
                for i in range(10)
            ]
    
    def get_available_pads(self, pad_type: PadType) -> List[VertiportPad]:
        """Get all available pads of a specific type"""
        pads = []
        if pad_type == PadType.LANDING:
            pads = self.landing_pads
        elif pad_type == PadType.CHARGING:
            pads = self.charging_pads
        elif pad_type == PadType.PARKING:
            pads = self.parking_pads
        
        return [pad for pad in pads if pad.can_accept_aircraft()]
    
    def get_utilization_stats(self) -> Dict[str, Any]:
        """Get utilization statistics for all pad types"""
        def calc_utilization(pads: List[VertiportPad]) -> Dict[str, Any]:
            total = len(pads)
            occupied = sum(1 for pad in pads if pad.is_occupied)
            return {
                "total": total,
                "occupied": occupied,
                "available": total - occupied,
                "utilization_rate": (occupied / total * 100) if total > 0 else 0
            }
        
        return {
            "landing_pads": calc_utilization(self.landing_pads),
            "charging_pads": calc_utilization(self.charging_pads),
            "parking_pads": calc_utilization(self.parking_pads)
        }
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert vertiport layout to dictionary for API responses"""
        return {
            "id": self.id,
            "name": self.name,
            "terminal_capacity": self.terminal_capacity,
            "security_checkpoints": self.security_checkpoints,
            "utilization_stats": self.get_utilization_stats(),
            "total_capacity": {
                "landing_pads": len(self.landing_pads),
                "charging_pads": len(self.charging_pads),
                "parking_pads": len(self.parking_pads)
            }
        }