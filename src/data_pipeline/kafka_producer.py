"""
Kafka Producer for Vertiport Digital Twin

Generates and streams synthetic operational data including:
- Flight schedules and telemetry
- Passenger arrival patterns
- Aircraft operational events
"""

import json
import time
import random
import asyncio
from datetime import datetime, timedelta
from typing import Dict, Any, List
from dataclasses import asdict
import logging
from kafka import KafkaProducer
from kafka.errors import KafkaError

from ..simulation.models import Aircraft, Passenger, AircraftState, PassengerState

logger = logging.getLogger(__name__)


class VertiportDataProducer:
    """Produces synthetic vertiport operational data to Kafka topics"""
    
    def __init__(self, bootstrap_servers: List[str] = None, batch_size: int = 100):
        self.bootstrap_servers = bootstrap_servers or ['localhost:9092']
        self.batch_size = batch_size
        self.producer = None
        self.running = False
        
        # Topics for different data streams
        self.topics = {
            'flight_events': 'vertiport.flight.events',
            'passenger_events': 'vertiport.passenger.events', 
            'aircraft_telemetry': 'vertiport.aircraft.telemetry',
            'facility_status': 'vertiport.facility.status'
        }
        
    def start_producer(self) -> bool:
        """Initialize and start the Kafka producer"""
        try:
            self.producer = KafkaProducer(
                bootstrap_servers=self.bootstrap_servers,
                value_serializer=lambda v: json.dumps(v, default=str).encode('utf-8'),
                key_serializer=lambda k: k.encode('utf-8') if k else None,
                acks='all',  # Wait for all replicas to acknowledge
                retries=3,
                max_in_flight_requests_per_connection=1,
                batch_size=self.batch_size,
                linger_ms=100  # Small batching delay for efficiency
            )
            self.running = True
            logger.info(f"Kafka producer started, connecting to {self.bootstrap_servers}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to start Kafka producer: {e}")
            return False
    
    def stop_producer(self) -> None:
        """Stop the Kafka producer"""
        self.running = False
        if self.producer:
            self.producer.flush()
            self.producer.close()
            logger.info("Kafka producer stopped")
    
    def generate_flight_event(self) -> Dict[str, Any]:
        """Generate a synthetic flight event"""
        event_types = ['arrival', 'departure', 'landing', 'takeoff', 'delay']
        aircraft_ids = [f"EVT{str(i).zfill(3)}" for i in range(1, 21)]
        
        event = {
            'event_id': f"flight_{int(time.time() * 1000)}_{random.randint(1000, 9999)}",
            'timestamp': datetime.utcnow().isoformat(),
            'event_type': random.choice(event_types),
            'aircraft_id': random.choice(aircraft_ids),
            'flight_number': random.choice(aircraft_ids),
            'vertiport_id': 'SFO_VERTIPORT_01',
            'metadata': {
                'battery_level': round(random.uniform(20.0, 100.0), 1),
                'passenger_count': random.randint(0, 4),
                'weather_conditions': random.choice(['clear', 'cloudy', 'light_rain', 'windy']),
                'delay_minutes': random.randint(0, 30) if random.random() < 0.2 else 0
            }
        }
        
        return event
    
    def generate_passenger_event(self) -> Dict[str, Any]:
        """Generate a synthetic passenger event"""
        event_types = ['arrival', 'security_start', 'security_complete', 'boarding', 'departure']
        passenger_names = ['Alice Johnson', 'Bob Smith', 'Carol Davis', 'David Wilson', 'Eva Brown']
        
        event = {
            'event_id': f"passenger_{int(time.time() * 1000)}_{random.randint(1000, 9999)}",
            'timestamp': datetime.utcnow().isoformat(),
            'event_type': random.choice(event_types),
            'passenger_id': f"PAX_{random.randint(10000, 99999)}",
            'passenger_name': random.choice(passenger_names),
            'vertiport_id': 'SFO_VERTIPORT_01',
            'flight_number': f"EVT{random.randint(1, 20):03d}",
            'metadata': {
                'arrival_time': (datetime.utcnow() - timedelta(minutes=random.randint(0, 60))).isoformat(),
                'queue_position': random.randint(1, 15),
                'processing_time_seconds': random.randint(180, 300),
                'has_priority': random.random() < 0.1  # 10% priority passengers
            }
        }
        
        return event
    
    def generate_aircraft_telemetry(self) -> Dict[str, Any]:
        """Generate synthetic aircraft telemetry data"""
        aircraft_ids = [f"EVT{str(i).zfill(3)}" for i in range(1, 21)]
        
        telemetry = {
            'telemetry_id': f"telem_{int(time.time() * 1000)}_{random.randint(1000, 9999)}",
            'timestamp': datetime.utcnow().isoformat(),
            'aircraft_id': random.choice(aircraft_ids),
            'vertiport_id': 'SFO_VERTIPORT_01',
            'position': {
                'latitude': 37.7749 + random.uniform(-0.01, 0.01),  # SF Bay Area
                'longitude': -122.4194 + random.uniform(-0.01, 0.01),
                'altitude_feet': random.randint(0, 2000),
                'heading_degrees': random.randint(0, 359)
            },
            'systems': {
                'battery_percentage': round(random.uniform(15.0, 100.0), 1),
                'battery_temperature_c': round(random.uniform(20.0, 45.0), 1),
                'motor_temperature_c': round(random.uniform(25.0, 60.0), 1),
                'rotor_rpm': random.randint(1500, 3000),
                'system_status': random.choice(['normal', 'warning', 'maintenance_required'])
            },
            'flight_data': {
                'speed_knots': random.randint(0, 120),
                'vertical_speed_fpm': random.randint(-500, 500),
                'fuel_flow_rate': round(random.uniform(0.5, 2.5), 2),
                'payload_weight_kg': random.randint(0, 400)
            }
        }
        
        return telemetry
    
    def generate_facility_status(self) -> Dict[str, Any]:
        """Generate synthetic vertiport facility status"""
        status = {
            'status_id': f"facility_{int(time.time() * 1000)}_{random.randint(1000, 9999)}",
            'timestamp': datetime.utcnow().isoformat(),
            'vertiport_id': 'SFO_VERTIPORT_01',
            'pads': {
                'landing': {
                    'total': 6,
                    'occupied': random.randint(0, 6),
                    'maintenance': random.randint(0, 1)
                },
                'charging': {
                    'total': 20,
                    'occupied': random.randint(10, 20),
                    'maintenance': random.randint(0, 2)
                },
                'parking': {
                    'total': 10,
                    'occupied': random.randint(2, 8),
                    'maintenance': random.randint(0, 1)
                }
            },
            'terminal': {
                'passenger_count': random.randint(50, 200),
                'security_queue_length': random.randint(0, 25),
                'average_wait_time_minutes': round(random.uniform(2.0, 15.0), 1)
            },
            'weather': {
                'temperature_c': round(random.uniform(10.0, 30.0), 1),
                'wind_speed_kph': round(random.uniform(0.0, 25.0), 1),
                'wind_direction': random.randint(0, 359),
                'visibility_km': round(random.uniform(5.0, 20.0), 1),
                'conditions': random.choice(['clear', 'partly_cloudy', 'overcast', 'light_rain'])
            }
        }
        
        return status
    
    async def send_event(self, topic: str, key: str, event: Dict[str, Any]) -> bool:
        """Send an event to a Kafka topic"""
        if not self.producer or not self.running:
            logger.warning("Producer not running, cannot send event")
            return False
        
        try:
            future = self.producer.send(topic, key=key, value=event)
            # Wait for the message to be sent
            record_metadata = future.get(timeout=10)
            logger.debug(f"Event sent to {record_metadata.topic}:{record_metadata.partition}:{record_metadata.offset}")
            return True
            
        except KafkaError as e:
            logger.error(f"Failed to send event to {topic}: {e}")
            return False
    
    async def start_streaming(self, interval_seconds: float = 1.0) -> None:
        """Start streaming synthetic data to all topics"""
        if not self.running:
            logger.error("Producer not started")
            return
        
        logger.info("Starting data streaming...")
        
        while self.running:
            try:
                # Generate and send different types of events
                if random.random() < 0.7:  # 70% chance
                    flight_event = self.generate_flight_event()
                    await self.send_event(
                        self.topics['flight_events'],
                        flight_event['aircraft_id'],
                        flight_event
                    )
                
                if random.random() < 0.6:  # 60% chance
                    passenger_event = self.generate_passenger_event()
                    await self.send_event(
                        self.topics['passenger_events'],
                        passenger_event['passenger_id'],
                        passenger_event
                    )
                
                if random.random() < 0.8:  # 80% chance
                    telemetry = self.generate_aircraft_telemetry()
                    await self.send_event(
                        self.topics['aircraft_telemetry'],
                        telemetry['aircraft_id'],
                        telemetry
                    )
                
                if random.random() < 0.3:  # 30% chance
                    facility_status = self.generate_facility_status()
                    await self.send_event(
                        self.topics['facility_status'],
                        facility_status['vertiport_id'],
                        facility_status
                    )
                
                await asyncio.sleep(interval_seconds)
                
            except Exception as e:
                logger.error(f"Error in streaming loop: {e}")
                await asyncio.sleep(5)  # Wait before retrying


# Convenience function for standalone usage
async def main():
    """Main function to run the data producer standalone"""
    import asyncio
    
    producer = VertiportDataProducer()
    
    try:
        if producer.start_producer():
            await producer.start_streaming(interval_seconds=2.0)
    except KeyboardInterrupt:
        logger.info("Shutting down producer...")
    finally:
        producer.stop_producer()


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())