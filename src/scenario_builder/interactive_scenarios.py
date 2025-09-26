"""
Interactive Scenario Builder for Vertiport Digital Twin
Drag-and-drop interface for creating "what-if" scenarios
"""

import json
import uuid
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from enum import Enum

class ScenarioType(Enum):
    """Types of scenarios"""
    WEATHER_IMPACT = "weather_impact"
    CAPACITY_TEST = "capacity_test" 
    EMERGENCY_RESPONSE = "emergency_response"
    MAINTENANCE_DOWNTIME = "maintenance_downtime"
    DEMAND_SURGE = "demand_surge"
    CUSTOM = "custom"

@dataclass
class ScenarioElement:
    """Individual scenario element"""
    id: str
    element_type: str
    name: str
    parameters: Dict
    start_time: int  # Minutes from scenario start
    duration: int    # Minutes
    position: Optional[Dict] = None  # UI position for drag-drop

@dataclass
class Scenario:
    """Complete scenario definition"""
    id: str
    name: str
    description: str
    scenario_type: ScenarioType
    duration_minutes: int
    elements: List[ScenarioElement]
    created_at: datetime
    created_by: str
    tags: List[str]
    expected_outcomes: Dict

class ScenarioBuilder:
    """Interactive scenario builder with drag-and-drop interface"""
    
    def __init__(self):
        self.scenarios = {}
        self.element_templates = self._load_element_templates()
        self.scenario_history = []
    
    def _load_element_templates(self) -> Dict:
        """Load predefined element templates"""
        return {
            "weather_event": {
                "name": "Weather Event",
                "icon": "cloud-rain",
                "color": "#3498db",
                "parameters": {
                    "weather_type": ["rain", "wind", "fog", "thunderstorm"],
                    "intensity": {"type": "slider", "min": 1, "max": 10, "default": 5},
                    "visibility": {"type": "slider", "min": 0.1, "max": 10.0, "default": 10.0},
                    "wind_speed": {"type": "slider", "min": 0, "max": 50, "default": 10}
                }
            },
            "aircraft_arrival": {
                "name": "Aircraft Arrival",
                "icon": "plane-arrival",
                "color": "#2ecc71",
                "parameters": {
                    "aircraft_count": {"type": "number", "min": 1, "max": 20, "default": 1},
                    "aircraft_type": ["electric_vtol", "helicopter", "conventional"],
                    "passenger_count": {"type": "slider", "min": 1, "max": 8, "default": 4},
                    "flight_origin": {"type": "text", "default": "Downtown"}
                }
            },
            "passenger_surge": {
                "name": "Passenger Surge",
                "icon": "users",
                "color": "#e74c3c",
                "parameters": {
                    "passenger_count": {"type": "slider", "min": 10, "max": 200, "default": 50},
                    "arrival_rate": {"type": "slider", "min": 1, "max": 10, "default": 3},
                    "destination_spread": {"type": "dropdown", "options": ["concentrated", "distributed"]},
                    "group_size": {"type": "slider", "min": 1, "max": 6, "default": 2}
                }
            },
            "equipment_failure": {
                "name": "Equipment Failure",
                "icon": "alert-triangle",
                "color": "#f39c12",
                "parameters": {
                    "equipment_type": ["landing_pad", "charging_station", "elevator", "baggage_system"],
                    "failure_severity": {"type": "dropdown", "options": ["minor", "major", "critical"]},
                    "repair_time": {"type": "slider", "min": 15, "max": 360, "default": 60},
                    "backup_available": {"type": "toggle", "default": True}
                }
            },
            "special_event": {
                "name": "Special Event",
                "icon": "calendar",
                "color": "#9b59b6",
                "parameters": {
                    "event_type": ["conference", "sports_event", "concert", "emergency"],
                    "impact_multiplier": {"type": "slider", "min": 1.1, "max": 5.0, "default": 2.0},
                    "duration_hours": {"type": "slider", "min": 1, "max": 12, "default": 4},
                    "geographic_area": {"type": "text", "default": "City Center"}
                }
            },
            "staff_adjustment": {
                "name": "Staff Adjustment",
                "icon": "user-check",
                "color": "#1abc9c",
                "parameters": {
                    "staff_type": ["security", "ground_crew", "customer_service", "maintenance"],
                    "adjustment_type": {"type": "dropdown", "options": ["increase", "decrease", "absent"]},
                    "percentage_change": {"type": "slider", "min": -50, "max": 100, "default": 0},
                    "shift_coverage": {"type": "dropdown", "options": ["partial", "full", "extended"]}
                }
            }
        }
    
    def create_scenario(self, scenario_data: Dict) -> Scenario:
        """Create a new scenario"""
        scenario = Scenario(
            id=str(uuid.uuid4()),
            name=scenario_data["name"],
            description=scenario_data.get("description", ""),
            scenario_type=ScenarioType(scenario_data.get("type", "custom")),
            duration_minutes=scenario_data.get("duration_minutes", 120),
            elements=[],
            created_at=datetime.now(),
            created_by=scenario_data.get("created_by", "system"),
            tags=scenario_data.get("tags", []),
            expected_outcomes=scenario_data.get("expected_outcomes", {})
        )
        
        self.scenarios[scenario.id] = scenario
        return scenario
    
    def add_element_to_scenario(self, scenario_id: str, element_data: Dict) -> ScenarioElement:
        """Add an element to a scenario"""
        if scenario_id not in self.scenarios:
            raise ValueError(f"Scenario {scenario_id} not found")
        
        element = ScenarioElement(
            id=str(uuid.uuid4()),
            element_type=element_data["element_type"],
            name=element_data["name"],
            parameters=element_data["parameters"],
            start_time=element_data["start_time"],
            duration=element_data["duration"],
            position=element_data.get("position")
        )
        
        self.scenarios[scenario_id].elements.append(element)
        return element
    
    def update_element(self, scenario_id: str, element_id: str, updates: Dict) -> bool:
        """Update an element in a scenario"""
        if scenario_id not in self.scenarios:
            return False
        
        scenario = self.scenarios[scenario_id]
        for element in scenario.elements:
            if element.id == element_id:
                for key, value in updates.items():
                    if hasattr(element, key):
                        setattr(element, key, value)
                return True
        
        return False
    
    def remove_element(self, scenario_id: str, element_id: str) -> bool:
        """Remove an element from a scenario"""
        if scenario_id not in self.scenarios:
            return False
        
        scenario = self.scenarios[scenario_id]
        initial_count = len(scenario.elements)
        scenario.elements = [e for e in scenario.elements if e.id != element_id]
        return len(scenario.elements) < initial_count
    
    def get_scenario_timeline(self, scenario_id: str) -> Dict:
        """Get scenario timeline for visualization"""
        if scenario_id not in self.scenarios:
            return {}
        
        scenario = self.scenarios[scenario_id]
        
        # Sort elements by start time
        sorted_elements = sorted(scenario.elements, key=lambda x: x.start_time)
        
        # Create timeline
        timeline = {
            "scenario_id": scenario_id,
            "scenario_name": scenario.name,
            "total_duration": scenario.duration_minutes,
            "timeline": []
        }
        
        for element in sorted_elements:
            timeline_item = {
                "element_id": element.id,
                "name": element.name,
                "type": element.element_type,
                "start_minute": element.start_time,
                "end_minute": element.start_time + element.duration,
                "parameters": element.parameters,
                "template": self.element_templates.get(element.element_type, {})
            }
            timeline["timeline"].append(timeline_item)
        
        return timeline
    
    def validate_scenario(self, scenario_id: str) -> Dict:
        """Validate scenario for logical consistency"""
        if scenario_id not in self.scenarios:
            return {"valid": False, "errors": ["Scenario not found"]}
        
        scenario = self.scenarios[scenario_id]
        errors = []
        warnings = []
        
        # Check for overlapping critical events
        critical_elements = [
            e for e in scenario.elements
            if e.element_type in ["equipment_failure", "emergency_response"]
        ]
        
        for i, elem1 in enumerate(critical_elements):
            for elem2 in critical_elements[i+1:]:
                if self._elements_overlap(elem1, elem2):
                    warnings.append(f"Critical events '{elem1.name}' and '{elem2.name}' overlap")
        
        # Check scenario duration
        max_element_end = max(
            [e.start_time + e.duration for e in scenario.elements] + [0]
        )
        
        if max_element_end > scenario.duration_minutes:
            errors.append(f"Elements extend beyond scenario duration ({max_element_end} > {scenario.duration_minutes})")
        
        # Check for impossible conditions
        weather_events = [e for e in scenario.elements if e.element_type == "weather_event"]
        for weather in weather_events:
            if weather.parameters.get("wind_speed", 0) > 40:
                if any(e.element_type == "aircraft_arrival" and 
                      self._elements_overlap(weather, e) for e in scenario.elements):
                    warnings.append(f"High wind speeds during aircraft arrivals may be unsafe")
        
        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings,
            "recommendations": self._generate_scenario_recommendations(scenario)
        }
    
    def _elements_overlap(self, elem1: ScenarioElement, elem2: ScenarioElement) -> bool:
        """Check if two elements overlap in time"""
        end1 = elem1.start_time + elem1.duration
        end2 = elem2.start_time + elem2.duration
        
        return not (end1 <= elem2.start_time or end2 <= elem1.start_time)
    
    def _generate_scenario_recommendations(self, scenario: Scenario) -> List[str]:
        """Generate recommendations for scenario improvement"""
        recommendations = []
        
        # Check for missing baseline elements
        has_aircraft = any(e.element_type == "aircraft_arrival" for e in scenario.elements)
        has_passengers = any(e.element_type == "passenger_surge" for e in scenario.elements)
        
        if not has_aircraft and not has_passengers:
            recommendations.append("Consider adding aircraft arrivals or passenger surge for realistic testing")
        
        # Check for weather considerations
        has_weather = any(e.element_type == "weather_event" for e in scenario.elements)
        if not has_weather and scenario.duration_minutes > 60:
            recommendations.append("Consider adding weather events for longer scenarios")
        
        # Check for staff considerations
        has_staff_changes = any(e.element_type == "staff_adjustment" for e in scenario.elements)
        if any(e.element_type == "equipment_failure" for e in scenario.elements) and not has_staff_changes:
            recommendations.append("Consider staff adjustments when equipment failures occur")
        
        return recommendations
    
    def clone_scenario(self, scenario_id: str, new_name: Optional[str] = None) -> Optional[Scenario]:
        """Clone an existing scenario"""
        if scenario_id not in self.scenarios:
            return None
        
        original = self.scenarios[scenario_id]
        
        # Create new scenario with cloned data
        cloned_scenario = Scenario(
            id=str(uuid.uuid4()),
            name=new_name or f"{original.name} (Copy)",
            description=original.description,
            scenario_type=original.scenario_type,
            duration_minutes=original.duration_minutes,
            elements=[],
            created_at=datetime.now(),
            created_by="cloned",
            tags=original.tags.copy(),
            expected_outcomes=original.expected_outcomes.copy()
        )
        
        # Clone elements
        for element in original.elements:
            cloned_element = ScenarioElement(
                id=str(uuid.uuid4()),
                element_type=element.element_type,
                name=element.name,
                parameters=element.parameters.copy(),
                start_time=element.start_time,
                duration=element.duration,
                position=element.position.copy() if element.position else None
            )
            cloned_scenario.elements.append(cloned_element)
        
        self.scenarios[cloned_scenario.id] = cloned_scenario
        return cloned_scenario
    
    def get_scenario_templates(self) -> Dict:
        """Get predefined scenario templates"""
        return {
            "peak_hour_rush": {
                "name": "Peak Hour Rush",
                "description": "High passenger volume during peak hours",
                "type": "demand_surge",
                "duration_minutes": 90,
                "elements": [
                    {
                        "element_type": "passenger_surge",
                        "name": "Morning Rush",
                        "start_time": 0,
                        "duration": 45,
                        "parameters": {"passenger_count": 80, "arrival_rate": 5}
                    },
                    {
                        "element_type": "aircraft_arrival",
                        "name": "Scheduled Arrivals",
                        "start_time": 15,
                        "duration": 60,
                        "parameters": {"aircraft_count": 12, "passenger_count": 4}
                    }
                ]
            },
            "weather_emergency": {
                "name": "Severe Weather Emergency",
                "description": "Operations during severe weather conditions",
                "type": "weather_impact",
                "duration_minutes": 180,
                "elements": [
                    {
                        "element_type": "weather_event",
                        "name": "Thunderstorm",
                        "start_time": 30,
                        "duration": 90,
                        "parameters": {"weather_type": "thunderstorm", "intensity": 8, "visibility": 2.0}
                    },
                    {
                        "element_type": "staff_adjustment",
                        "name": "Emergency Staff",
                        "start_time": 45,
                        "duration": 120,
                        "parameters": {"staff_type": "ground_crew", "adjustment_type": "increase", "percentage_change": 50}
                    }
                ]
            },
            "equipment_cascade_failure": {
                "name": "Cascade Equipment Failure",
                "description": "Multiple equipment failures in sequence",
                "type": "maintenance_downtime",
                "duration_minutes": 240,
                "elements": [
                    {
                        "element_type": "equipment_failure",
                        "name": "Charging Station Failure",
                        "start_time": 15,
                        "duration": 120,
                        "parameters": {"equipment_type": "charging_station", "failure_severity": "major"}
                    },
                    {
                        "element_type": "equipment_failure",
                        "name": "Landing Pad Issue",
                        "start_time": 60,
                        "duration": 90,
                        "parameters": {"equipment_type": "landing_pad", "failure_severity": "minor"}
                    }
                ]
            }
        }
    
    def export_scenario(self, scenario_id: str) -> Optional[Dict]:
        """Export scenario to JSON format"""
        if scenario_id not in self.scenarios:
            return None
        
        scenario = self.scenarios[scenario_id]
        
        export_data = {
            "scenario": {
                "id": scenario.id,
                "name": scenario.name,
                "description": scenario.description,
                "type": scenario.scenario_type.value,
                "duration_minutes": scenario.duration_minutes,
                "created_at": scenario.created_at.isoformat(),
                "created_by": scenario.created_by,
                "tags": scenario.tags,
                "expected_outcomes": scenario.expected_outcomes
            },
            "elements": [
                {
                    "id": elem.id,
                    "element_type": elem.element_type,
                    "name": elem.name,
                    "parameters": elem.parameters,
                    "start_time": elem.start_time,
                    "duration": elem.duration,
                    "position": elem.position
                }
                for elem in scenario.elements
            ],
            "export_version": "1.0",
            "exported_at": datetime.now().isoformat()
        }
        
        return export_data
    
    def import_scenario(self, import_data: Dict) -> Optional[Scenario]:
        """Import scenario from JSON format"""
        try:
            scenario_data = import_data["scenario"]
            elements_data = import_data["elements"]
            
            # Create scenario
            scenario = Scenario(
                id=str(uuid.uuid4()),  # Generate new ID
                name=scenario_data["name"],
                description=scenario_data["description"],
                scenario_type=ScenarioType(scenario_data["type"]),
                duration_minutes=scenario_data["duration_minutes"],
                elements=[],
                created_at=datetime.now(),  # Update creation time
                created_by=scenario_data.get("created_by", "imported"),
                tags=scenario_data.get("tags", []),
                expected_outcomes=scenario_data.get("expected_outcomes", {})
            )
            
            # Create elements
            for elem_data in elements_data:
                element = ScenarioElement(
                    id=str(uuid.uuid4()),  # Generate new ID
                    element_type=elem_data["element_type"],
                    name=elem_data["name"],
                    parameters=elem_data["parameters"],
                    start_time=elem_data["start_time"],
                    duration=elem_data["duration"],
                    position=elem_data.get("position")
                )
                scenario.elements.append(element)
            
            self.scenarios[scenario.id] = scenario
            return scenario
            
        except Exception as e:
            print(f"Failed to import scenario: {e}")
            return None