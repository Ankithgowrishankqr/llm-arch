"""
Vertiport Digital Twin - Simulation Engine

This module contains the core simulation engine that manages the lifecycle of
aircraft operations and passenger flow through the vertiport.
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
import random
import asyncio

from .models import (
    Aircraft, Passenger, VertiportLayout, VertiportPad,
    AircraftState, PassengerState, PadType
)

logger = logging.getLogger(__name__)


@dataclass
class SimulationMetrics:
    """Tracks key performance metrics for the simulation"""
    total_flights: int = 0
    total_passengers: int = 0
    avg_aircraft_turnaround_time: float = 0.0
    avg_passenger_wait_time: float = 0.0
    peak_passenger_load: int = 0
    charging_station_peak_utilization: float = 0.0
    security_queue_peak_length: int = 0
    operational_efficiency: float = 0.0  # Overall efficiency score
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "total_flights": self.total_flights,
            "total_passengers": self.total_passengers,
            "avg_aircraft_turnaround_time_minutes": self.avg_aircraft_turnaround_time,
            "avg_passenger_wait_time_minutes": self.avg_passenger_wait_time,
            "peak_passenger_load": self.peak_passenger_load,
            "charging_station_peak_utilization": self.charging_station_peak_utilization,
            "security_queue_peak_length": self.security_queue_peak_length,
            "operational_efficiency": self.operational_efficiency
        }


class VertiportSimulationEngine:
    """
    Core simulation engine for vertiport operations.
    
    Manages aircraft lifecycle, passenger flow, and resource allocation
    in a discrete event simulation framework.
    """
    
    def __init__(self, vertiport_layout: Optional[VertiportLayout] = None):
        self.vertiport = vertiport_layout or VertiportLayout()
        self.aircraft: Dict[str, Aircraft] = {}
        self.passengers: Dict[str, Passenger] = {}
        self.metrics = SimulationMetrics()
        self.simulation_time = datetime.now()
        self.start_time = datetime.now()
        self.is_running = False
        self.is_paused = False
        self.time_acceleration = 1.0  # Real-time multiplier
        self.event_count = 0
        
        # Queues for tracking workflow
        self.security_queue: List[str] = []  # Passenger IDs
        self.boarding_queue: Dict[str, List[str]] = {}  # Flight -> Passenger IDs
        
        logger.info(f"Simulation engine initialized with vertiport: {self.vertiport.name}")
    
    async def start_simulation(self) -> None:
        """Start the simulation engine"""
        self.is_running = True
        logger.info("Simulation started")
        
        # Initialize with some default aircraft and passengers for demo
        await self._initialize_demo_data()
        
        # Start the main simulation loop
        asyncio.create_task(self._simulation_loop())
    
    async def stop_simulation(self) -> None:
        """Stop the simulation engine"""
        self.is_running = False
        self.is_paused = False
        logger.info("Simulation stopped")

    async def pause_simulation(self) -> None:
        """Pause the simulation engine"""
        if self.is_running:
            self.is_paused = True
            logger.info("Simulation paused")
        else:
            logger.warning("Cannot pause - simulation is not running")

    async def resume_simulation(self) -> None:
        """Resume the simulation engine"""
        if self.is_running and self.is_paused:
            self.is_paused = False
            logger.info("Simulation resumed")
        else:
            logger.warning("Cannot resume - simulation is not paused")
    
    async def _simulation_loop(self) -> None:
        """Main simulation loop - processes events and updates states"""
        while self.is_running:
            try:
                # Check if paused - skip processing but maintain loop
                if not self.is_paused:
                    # Advance simulation time
                    self.simulation_time += timedelta(seconds=30 * self.time_acceleration)
                    
                    # Process aircraft state transitions
                    await self._process_aircraft_operations()
                    
                    # Process passenger flow
                    await self._process_passenger_flow()
                    
                    # Update metrics
                    self._update_metrics()
                    
                    # Increment event counter
                    self.event_count += 1
                
                # Sleep for real-time simulation (30 seconds in simulation = 1 second real time by default)
                await asyncio.sleep(1.0 / self.time_acceleration)
                
            except Exception as e:
                logger.error(f"Error in simulation loop: {e}")
                await asyncio.sleep(1)
    
    async def _initialize_demo_data(self) -> None:
        """Initialize simulation with demo aircraft and passengers"""
        # Add some demo aircraft
        demo_aircraft = [
            Aircraft(
                flight_number="EVT001",
                state=AircraftState.CHARGING,
                battery_level=45.0,
                current_passengers=3,
                arrival_time=self.simulation_time - timedelta(minutes=25)
            ),
            Aircraft(
                flight_number="EVT002", 
                state=AircraftState.APPROACHING,
                battery_level=75.0,
                current_passengers=4,
                arrival_time=self.simulation_time + timedelta(minutes=5)
            ),
            Aircraft(
                flight_number="EVT003",
                state=AircraftState.BOARDING,
                battery_level=85.0,
                current_passengers=0,
                arrival_time=self.simulation_time - timedelta(minutes=45)
            )
        ]
        
        for aircraft in demo_aircraft:
            self.aircraft[aircraft.id] = aircraft
            
            # Assign pads for landed aircraft
            if aircraft.state in [AircraftState.CHARGING, AircraftState.BOARDING]:
                if aircraft.state == AircraftState.CHARGING:
                    available_charging = self.vertiport.get_available_pads(PadType.CHARGING)
                    if available_charging:
                        pad = available_charging[0]
                        pad.assign_aircraft(aircraft.id)
                        aircraft.assigned_pad = pad.id
                        aircraft.charging_start_time = aircraft.arrival_time + timedelta(minutes=10)
                        aircraft.charging_duration = timedelta(minutes=35)
        
        # Add demo passengers
        demo_passengers = [
            Passenger(
                name="Alice Johnson",
                flight_number="EVT003",
                state=PassengerState.BOARDING,
                arrival_time=self.simulation_time - timedelta(minutes=20)
            ),
            Passenger(
                name="Bob Smith", 
                flight_number="EVT004",
                state=PassengerState.SECURITY_CHECK,
                arrival_time=self.simulation_time - timedelta(minutes=10),
                security_start_time=self.simulation_time - timedelta(minutes=5)
            ),
            Passenger(
                name="Carol Davis",
                flight_number="EVT004", 
                state=PassengerState.WAITING,
                arrival_time=self.simulation_time - timedelta(minutes=15)
            )
        ]
        
        for passenger in demo_passengers:
            self.passengers[passenger.id] = passenger
            if passenger.state == PassengerState.SECURITY_CHECK:
                self.security_queue.append(passenger.id)
    
    async def _process_aircraft_operations(self) -> None:
        """Process aircraft state transitions and operations"""
        for aircraft in self.aircraft.values():
            try:
                if aircraft.state == AircraftState.APPROACHING:
                    await self._handle_aircraft_landing(aircraft)
                elif aircraft.state == AircraftState.LANDED:
                    await self._handle_aircraft_after_landing(aircraft)
                elif aircraft.state == AircraftState.TAXIING:
                    await self._handle_aircraft_taxiing(aircraft)
                elif aircraft.state == AircraftState.CHARGING:
                    await self._handle_aircraft_charging(aircraft)
                elif aircraft.state == AircraftState.BOARDING:
                    await self._handle_aircraft_boarding(aircraft)
                elif aircraft.state == AircraftState.DEPARTING:
                    await self._handle_aircraft_departure(aircraft)
                    
            except Exception as e:
                logger.error(f"Error processing aircraft {aircraft.id}: {e}")
    
    async def _handle_aircraft_landing(self, aircraft: Aircraft) -> None:
        """Handle aircraft landing process"""
        if aircraft.arrival_time and self.simulation_time >= aircraft.arrival_time:
            # Try to assign a landing pad
            available_landing = self.vertiport.get_available_pads(PadType.LANDING)
            if available_landing:
                pad = available_landing[0]
                pad.assign_aircraft(aircraft.id)
                aircraft.assigned_pad = pad.id
                aircraft.state = AircraftState.LANDED
                logger.info(f"Aircraft {aircraft.flight_number} landed on {pad.name}")
    
    async def _handle_aircraft_after_landing(self, aircraft: Aircraft) -> None:
        """Handle aircraft operations after landing"""
        # Simulate 5-minute delay after landing before next action
        if aircraft.arrival_time and self.simulation_time >= aircraft.arrival_time + timedelta(minutes=5):
            # Release landing pad
            if aircraft.assigned_pad:
                for pad in self.vertiport.landing_pads:
                    if pad.id == aircraft.assigned_pad:
                        pad.release_aircraft()
                        break
                aircraft.assigned_pad = None
            
            # Determine next action based on battery level
            if aircraft.needs_charging():
                # Try to get charging pad
                available_charging = self.vertiport.get_available_pads(PadType.CHARGING)
                if available_charging:
                    pad = available_charging[0]
                    pad.assign_aircraft(aircraft.id)
                    aircraft.assigned_pad = pad.id
                    aircraft.state = AircraftState.CHARGING
                    aircraft.charging_start_time = self.simulation_time
                    aircraft.charging_duration = timedelta(minutes=30 + random.randint(-5, 10))
                    logger.info(f"Aircraft {aircraft.flight_number} moved to charging on {pad.name}")
                else:
                    aircraft.state = AircraftState.TAXIING  # Wait for charging pad
                    logger.info(f"Aircraft {aircraft.flight_number} taxiing, waiting for available charging pad")
            else:
                # Go directly to boarding
                aircraft.state = AircraftState.BOARDING
                logger.info(f"Aircraft {aircraft.flight_number} ready for boarding")
    
    async def _handle_aircraft_charging(self, aircraft: Aircraft) -> None:
        """Handle aircraft charging process"""
        if aircraft.charging_complete():
            # Release charging pad
            if aircraft.assigned_pad:
                for pad in self.vertiport.charging_pads:
                    if pad.id == aircraft.assigned_pad:
                        pad.release_aircraft()
                        break
                aircraft.assigned_pad = None
            
            # Update battery level
            aircraft.battery_level = min(100.0, aircraft.battery_level + 50.0)
            aircraft.state = AircraftState.BOARDING
            logger.info(f"Aircraft {aircraft.flight_number} finished charging, ready for boarding")
    
    async def _handle_aircraft_taxiing(self, aircraft: Aircraft) -> None:
        """Handle aircraft in taxiing state (waiting for resources)"""
        # Check if aircraft needs charging and charging pads are now available
        if aircraft.needs_charging():
            available_charging = self.vertiport.get_available_pads(PadType.CHARGING)
            if available_charging:
                pad = available_charging[0]
                pad.assign_aircraft(aircraft.id)
                aircraft.assigned_pad = pad.id
                aircraft.state = AircraftState.CHARGING
                aircraft.charging_start_time = self.simulation_time
                aircraft.charging_duration = timedelta(minutes=30 + random.randint(-5, 10))
                logger.info(f"Aircraft {aircraft.flight_number} found charging pad {pad.name}, moving from taxiing to charging")
                return
        
        # If aircraft doesn't need charging or has been waiting too long, proceed to boarding
        taxi_time_limit = timedelta(minutes=15)  # Maximum time to wait for charging
        if (not aircraft.needs_charging() or 
            (aircraft.arrival_time and self.simulation_time >= aircraft.arrival_time + taxi_time_limit)):
            
            aircraft.state = AircraftState.BOARDING
            logger.info(f"Aircraft {aircraft.flight_number} proceeding to boarding from taxiing")
        
        # If still waiting and time limit not reached, stay in taxiing state
        # (will be checked again in next simulation cycle)
    
    async def _handle_aircraft_boarding(self, aircraft: Aircraft) -> None:
        """Handle aircraft boarding process"""
        # Check if passengers are ready for this flight
        ready_passengers = [
            p for p in self.passengers.values() 
            if p.flight_number == aircraft.flight_number and p.state == PassengerState.WAITING
        ]
        
        if len(ready_passengers) >= aircraft.passenger_capacity or (
            len(ready_passengers) > 0 and self.simulation_time >= aircraft.arrival_time + timedelta(minutes=30)
        ):
            # Start boarding
            passengers_to_board = ready_passengers[:aircraft.passenger_capacity]
            for passenger in passengers_to_board:
                passenger.state = PassengerState.BOARDING
                passenger.boarding_time = self.simulation_time
            
            # Simulate boarding time (5 minutes)
            aircraft.departure_time = self.simulation_time + timedelta(minutes=5)
            aircraft.state = AircraftState.DEPARTING
            aircraft.current_passengers = len(passengers_to_board)
    
    async def _handle_aircraft_departure(self, aircraft: Aircraft) -> None:
        """Handle aircraft departure process"""
        if aircraft.departure_time and self.simulation_time >= aircraft.departure_time:
            # Complete passenger boarding
            for passenger in self.passengers.values():
                if passenger.flight_number == aircraft.flight_number and passenger.state == PassengerState.BOARDING:
                    passenger.state = PassengerState.DEPARTED
            
            aircraft.state = AircraftState.DEPARTED
            self.metrics.total_flights += 1
            logger.info(f"Aircraft {aircraft.flight_number} departed with {aircraft.current_passengers} passengers")
    
    async def _process_passenger_flow(self) -> None:
        """Process passenger flow through security, waiting, and boarding"""
        # Process security queue
        await self._process_security_queue()
        
        # Move passengers from security to waiting
        for passenger in self.passengers.values():
            if passenger.state == PassengerState.SECURITY_CHECK:
                # Simulate 3-5 minute security check
                if (passenger.security_start_time and 
                    self.simulation_time >= passenger.security_start_time + timedelta(minutes=random.randint(3, 5))):
                    passenger.state = PassengerState.WAITING
                    if passenger.id in self.security_queue:
                        self.security_queue.remove(passenger.id)
                    logger.info(f"Passenger {passenger.name} cleared security")
    
    async def _process_security_queue(self) -> None:
        """Process passengers through security checkpoints"""
        # Simulate processing rate: each checkpoint processes 1 passenger every 3-5 minutes
        processing_capacity = self.vertiport.security_checkpoints
        
        # Start security for passengers in queue
        in_process = sum(1 for p in self.passengers.values() if p.state == PassengerState.SECURITY_CHECK)
        can_process = processing_capacity - in_process
        
        for _ in range(min(can_process, len(self.security_queue))):
            passenger_id = self.security_queue[0]  # FIFO
            passenger = self.passengers.get(passenger_id)
            if passenger and passenger.state == PassengerState.ARRIVED:
                passenger.state = PassengerState.SECURITY_CHECK
                passenger.security_start_time = self.simulation_time
    
    def _update_metrics(self) -> None:
        """Update simulation metrics"""
        # Count current passengers
        current_passenger_count = len([p for p in self.passengers.values() if p.state != PassengerState.DEPARTED])
        self.metrics.peak_passenger_load = max(self.metrics.peak_passenger_load, current_passenger_count)
        
        # Calculate security queue length
        self.metrics.security_queue_peak_length = max(self.metrics.security_queue_peak_length, len(self.security_queue))
        
        # Calculate charging utilization
        charging_utilization = (
            sum(1 for pad in self.vertiport.charging_pads if pad.is_occupied) / 
            len(self.vertiport.charging_pads) * 100
        )
        self.metrics.charging_station_peak_utilization = max(
            self.metrics.charging_station_peak_utilization, charging_utilization
        )
        
        # Calculate average wait times
        waiting_passengers = [p for p in self.passengers.values() if p.state in [
            PassengerState.ARRIVED, PassengerState.SECURITY_CHECK, PassengerState.WAITING
        ]]
        if waiting_passengers:
            avg_wait = sum(p.total_wait_time().total_seconds() for p in waiting_passengers) / len(waiting_passengers) / 60
            self.metrics.avg_passenger_wait_time = avg_wait
        
        # Calculate operational efficiency (simplified metric)
        self.metrics.operational_efficiency = min(100.0, (
            (100 - charging_utilization) * 0.3 +  # Lower charging usage is better
            (100 - len(self.security_queue) * 2) * 0.4 +  # Shorter security queues are better
            (100 - self.metrics.avg_passenger_wait_time * 2) * 0.3  # Shorter wait times are better
        ))
    
    def get_current_status(self) -> Dict[str, Any]:
        """Get current simulation status"""
        return {
            "simulation_time": self.simulation_time.isoformat(),
            "is_running": self.is_running,
            "is_paused": self.is_paused,
            "aircraft_count": len([a for a in self.aircraft.values() if a.state != AircraftState.DEPARTED]),
            "passenger_count": len([p for p in self.passengers.values() if p.state != PassengerState.DEPARTED]),
            "vertiport_status": self.vertiport.to_dict(),
            "metrics": self.metrics.to_dict(),
            "security_queue_length": len(self.security_queue)
        }
    
    def get_runtime_stats(self) -> Dict[str, Any]:
        """Get real-time simulation runtime statistics"""
        uptime = datetime.now() - self.start_time
        events_per_second = self.event_count / max(uptime.total_seconds(), 1)
        
        return {
            "uptime_minutes": round(uptime.total_seconds() / 60, 2),
            "total_events": self.event_count,
            "events_per_second": round(events_per_second, 2),
            "time_acceleration": self.time_acceleration,
            "simulation_start_time": self.start_time.isoformat()
        }
    
    def simulate_scenario(self, scenario_description: str) -> Dict[str, Any]:
        """
        Simulate a specific scenario based on natural language description
        This is a simplified implementation for the MVP
        """
        results = {"scenario": scenario_description, "impact": {}}
        
        # Parse common scenarios
        if "delay" in scenario_description.lower():
            # Simulate flight delays
            delay_minutes = 15  # Default delay
            if "15" in scenario_description:
                delay_minutes = 15
            elif "30" in scenario_description:
                delay_minutes = 30
            
            # Apply delay to approaching aircraft
            delayed_aircraft = 0
            for aircraft in self.aircraft.values():
                if aircraft.state == AircraftState.APPROACHING:
                    aircraft.arrival_time += timedelta(minutes=delay_minutes)
                    delayed_aircraft += 1
            
            results["impact"] = {
                "delayed_aircraft": delayed_aircraft,
                "delay_minutes": delay_minutes,
                "estimated_passenger_wait_increase": delay_minutes * 0.8,
                "charging_utilization_change": "+5%"
            }
        
        elif "capacity" in scenario_description.lower() or "passenger" in scenario_description.lower():
            # Passenger load scenarios
            current_passengers = len([p for p in self.passengers.values() if p.state != PassengerState.DEPARTED])
            results["impact"] = {
                "current_passenger_load": current_passengers,
                "terminal_capacity": self.vertiport.terminal_capacity,
                "utilization_rate": f"{(current_passengers / self.vertiport.terminal_capacity) * 100:.1f}%"
            }
        
        return results
    
    async def add_aircraft(self, aircraft: Aircraft) -> bool:
        """Add a new aircraft to the simulation"""
        self.aircraft[aircraft.id] = aircraft
        logger.info(f"Added aircraft {aircraft.flight_number} to simulation")
        return True
    
    async def add_passenger(self, passenger: Passenger) -> bool:
        """Add a new passenger to the simulation"""
        self.passengers[passenger.id] = passenger
        if passenger.state == PassengerState.ARRIVED:
            self.security_queue.append(passenger.id)
        logger.info(f"Added passenger {passenger.name} to simulation")
        return True