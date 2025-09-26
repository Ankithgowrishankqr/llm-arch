"""
Maintenance and Asset Management System for Vertiport Operations
Predictive maintenance scheduling and asset lifecycle tracking
"""

import json
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from enum import Enum
import uuid

class MaintenanceType(Enum):
    """Types of maintenance activities"""
    PREVENTIVE = "preventive"
    CORRECTIVE = "corrective"
    PREDICTIVE = "predictive"
    EMERGENCY = "emergency"
    INSPECTION = "inspection"

class EquipmentStatus(Enum):
    """Equipment operational status"""
    OPERATIONAL = "operational"
    MAINTENANCE = "maintenance"
    FAILED = "failed"
    DECOMMISSIONED = "decommissioned"
    TESTING = "testing"

class Priority(Enum):
    """Maintenance priority levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

@dataclass
class Equipment:
    """Equipment asset information"""
    id: str
    name: str
    equipment_type: str
    location: str
    manufacturer: str
    model: str
    serial_number: str
    installation_date: datetime
    last_maintenance: Optional[datetime]
    next_maintenance: Optional[datetime]
    status: EquipmentStatus
    operating_hours: float
    maintenance_history: List[Dict]
    warranty_expiry: Optional[datetime]
    specifications: Dict

@dataclass
class MaintenanceTask:
    """Maintenance task definition"""
    id: str
    equipment_id: str
    task_type: MaintenanceType
    priority: Priority
    title: str
    description: str
    estimated_duration: int  # minutes
    required_skills: List[str]
    required_parts: List[Dict]
    scheduled_date: datetime
    assigned_technician: Optional[str]
    status: str  # scheduled, in_progress, completed, cancelled
    created_date: datetime
    completed_date: Optional[datetime]
    cost_estimate: float
    actual_cost: Optional[float]

class MaintenanceManager:
    """Central maintenance management system"""
    
    def __init__(self):
        self.equipment_registry: Dict[str, Equipment] = {}
        self.maintenance_tasks: Dict[str, MaintenanceTask] = {}
        self.technicians: Dict[str, Dict] = {}
        self.parts_inventory: Dict[str, Dict] = {}
        self.maintenance_rules: List[Dict] = []
        
        # Load default maintenance rules
        self._load_default_maintenance_rules()
        
        # Initialize sample equipment
        self._initialize_sample_equipment()
    
    def _load_default_maintenance_rules(self):
        """Load default maintenance scheduling rules"""
        self.maintenance_rules = [
            {
                "equipment_type": "charging_station",
                "maintenance_type": MaintenanceType.PREVENTIVE,
                "interval_hours": 2000,
                "description": "Quarterly charging station inspection",
                "estimated_duration": 120,
                "required_skills": ["electrical", "safety_certified"]
            },
            {
                "equipment_type": "landing_pad",
                "maintenance_type": MaintenanceType.INSPECTION,
                "interval_hours": 720,
                "description": "Monthly landing pad surface inspection",
                "estimated_duration": 60,
                "required_skills": ["structural", "safety_certified"]
            },
            {
                "equipment_type": "elevator",
                "maintenance_type": MaintenanceType.PREVENTIVE,
                "interval_hours": 1000,
                "description": "Elevator safety and mechanical check",
                "estimated_duration": 180,
                "required_skills": ["mechanical", "elevator_certified"]
            },
            {
                "equipment_type": "lighting_system",
                "maintenance_type": MaintenanceType.PREVENTIVE,
                "interval_hours": 4000,
                "description": "Lighting system maintenance",
                "estimated_duration": 90,
                "required_skills": ["electrical"]
            },
            {
                "equipment_type": "baggage_system",
                "maintenance_type": MaintenanceType.PREVENTIVE,
                "interval_hours": 1500,
                "description": "Baggage conveyor system maintenance",
                "estimated_duration": 240,
                "required_skills": ["mechanical", "automation"]
            }
        ]
    
    def _initialize_sample_equipment(self):
        """Initialize sample equipment for demonstration"""
        sample_equipment = [
            {
                "name": "Charging Station Alpha-1",
                "equipment_type": "charging_station",
                "location": "Terminal A - Zone 1",
                "manufacturer": "ElectricAir Systems",
                "model": "EAS-CS-500",
                "specifications": {"power_output": "500kW", "charging_ports": 4}
            },
            {
                "name": "Landing Pad LP-01",
                "equipment_type": "landing_pad", 
                "location": "North Landing Area",
                "manufacturer": "AeroGround Inc",
                "model": "AG-LP-Standard",
                "specifications": {"load_capacity": "2500kg", "surface_type": "reinforced_concrete"}
            },
            {
                "name": "Passenger Elevator PE-01",
                "equipment_type": "elevator",
                "location": "Terminal A - Central",
                "manufacturer": "VerticalLift Co",
                "model": "VL-PE-2000",
                "specifications": {"capacity": "20_passengers", "floors": 3}
            }
        ]
        
        for equip_data in sample_equipment:
            equipment = Equipment(
                id=str(uuid.uuid4()),
                name=equip_data["name"],
                equipment_type=equip_data["equipment_type"],
                location=equip_data["location"],
                manufacturer=equip_data["manufacturer"],
                model=equip_data["model"],
                serial_number=f"SN{datetime.now().strftime('%Y%m%d')}{len(self.equipment_registry):03d}",
                installation_date=datetime.now() - timedelta(days=365),
                last_maintenance=datetime.now() - timedelta(days=90),
                next_maintenance=None,
                status=EquipmentStatus.OPERATIONAL,
                operating_hours=2000.0,
                maintenance_history=[],
                warranty_expiry=datetime.now() + timedelta(days=730),
                specifications=equip_data["specifications"]
            )
            
            self.equipment_registry[equipment.id] = equipment
            # Schedule next maintenance
            self._schedule_next_maintenance(equipment.id)
    
    def add_equipment(self, equipment_data: Dict) -> Equipment:
        """Add new equipment to registry"""
        equipment = Equipment(
            id=equipment_data.get("id", str(uuid.uuid4())),
            name=equipment_data["name"],
            equipment_type=equipment_data["equipment_type"],
            location=equipment_data["location"],
            manufacturer=equipment_data["manufacturer"],
            model=equipment_data["model"],
            serial_number=equipment_data["serial_number"],
            installation_date=datetime.fromisoformat(equipment_data.get("installation_date", datetime.now().isoformat())),
            last_maintenance=None,
            next_maintenance=None,
            status=EquipmentStatus.OPERATIONAL,
            operating_hours=0.0,
            maintenance_history=[],
            warranty_expiry=datetime.fromisoformat(equipment_data["warranty_expiry"]) if "warranty_expiry" in equipment_data else None,
            specifications=equipment_data.get("specifications", {})
        )
        
        self.equipment_registry[equipment.id] = equipment
        self._schedule_next_maintenance(equipment.id)
        
        return equipment
    
    def _schedule_next_maintenance(self, equipment_id: str):
        """Schedule next maintenance for equipment based on rules"""
        if equipment_id not in self.equipment_registry:
            return
        
        equipment = self.equipment_registry[equipment_id]
        
        # Find applicable maintenance rule
        applicable_rule = None
        for rule in self.maintenance_rules:
            if rule["equipment_type"] == equipment.equipment_type:
                applicable_rule = rule
                break
        
        if not applicable_rule:
            return
        
        # Calculate next maintenance date
        hours_since_last = equipment.operating_hours
        if equipment.last_maintenance:
            hours_since_last = 100  # Simplified calculation
        
        if hours_since_last >= applicable_rule["interval_hours"] * 0.8:
            # Schedule maintenance soon
            next_date = datetime.now() + timedelta(days=7)
            priority = Priority.HIGH
        else:
            # Schedule based on remaining hours
            remaining_hours = applicable_rule["interval_hours"] - hours_since_last
            days_remaining = max(1, remaining_hours / 24)  # Assuming 24 hours operation per day
            next_date = datetime.now() + timedelta(days=days_remaining)
            priority = Priority.MEDIUM
        
        equipment.next_maintenance = next_date
        
        # Create maintenance task
        task = MaintenanceTask(
            id=str(uuid.uuid4()),
            equipment_id=equipment_id,
            task_type=applicable_rule["maintenance_type"],
            priority=priority,
            title=f"{applicable_rule['description']} - {equipment.name}",
            description=applicable_rule["description"],
            estimated_duration=applicable_rule["estimated_duration"],
            required_skills=applicable_rule["required_skills"],
            required_parts=[],  # Would be populated based on maintenance type
            scheduled_date=next_date,
            assigned_technician=None,
            status="scheduled",
            created_date=datetime.now(),
            completed_date=None,
            cost_estimate=self._estimate_maintenance_cost(applicable_rule),
            actual_cost=None
        )
        
        self.maintenance_tasks[task.id] = task
    
    def _estimate_maintenance_cost(self, rule: Dict) -> float:
        """Estimate maintenance cost based on rule"""
        base_cost_per_hour = 85.0  # Technician hourly rate
        duration_hours = rule["estimated_duration"] / 60.0
        
        # Add material costs based on maintenance type
        material_multiplier = {
            MaintenanceType.PREVENTIVE: 0.3,
            MaintenanceType.CORRECTIVE: 0.8,
            MaintenanceType.PREDICTIVE: 0.4,
            MaintenanceType.EMERGENCY: 1.5,
            MaintenanceType.INSPECTION: 0.1
        }
        
        labor_cost = duration_hours * base_cost_per_hour
        material_cost = labor_cost * material_multiplier.get(rule["maintenance_type"], 0.5)
        
        return round(labor_cost + material_cost, 2)
    
    def get_maintenance_schedule(self, days_ahead: int = 30) -> List[Dict]:
        """Get maintenance schedule for next N days"""
        cutoff_date = datetime.now() + timedelta(days=days_ahead)
        
        scheduled_tasks = []
        for task in self.maintenance_tasks.values():
            if (task.status == "scheduled" and 
                task.scheduled_date <= cutoff_date):
                
                equipment = self.equipment_registry.get(task.equipment_id)
                scheduled_tasks.append({
                    "task_id": task.id,
                    "equipment_name": equipment.name if equipment else "Unknown",
                    "equipment_type": equipment.equipment_type if equipment else "Unknown",
                    "location": equipment.location if equipment else "Unknown",
                    "task_type": task.task_type.value,
                    "priority": task.priority.value,
                    "scheduled_date": task.scheduled_date.isoformat(),
                    "estimated_duration": task.estimated_duration,
                    "cost_estimate": task.cost_estimate,
                    "required_skills": task.required_skills,
                    "assigned_technician": task.assigned_technician,
                    "title": task.title
                })
        
        # Sort by scheduled date
        scheduled_tasks.sort(key=lambda x: x["scheduled_date"])
        
        return scheduled_tasks
    
    def assign_technician(self, task_id: str, technician_id: str) -> bool:
        """Assign technician to maintenance task"""
        if task_id in self.maintenance_tasks and technician_id in self.technicians:
            task = self.maintenance_tasks[task_id]
            technician = self.technicians[technician_id]
            
            # Check if technician has required skills
            required_skills = set(task.required_skills)
            technician_skills = set(technician.get("skills", []))
            
            if not required_skills.issubset(technician_skills):
                return False
            
            task.assigned_technician = technician_id
            return True
        
        return False
    
    def complete_maintenance_task(self, task_id: str, completion_data: Dict) -> bool:
        """Mark maintenance task as completed"""
        if task_id not in self.maintenance_tasks:
            return False
        
        task = self.maintenance_tasks[task_id]
        equipment = self.equipment_registry.get(task.equipment_id)
        
        if not equipment:
            return False
        
        # Update task
        task.status = "completed"
        task.completed_date = datetime.now()
        task.actual_cost = completion_data.get("actual_cost", task.cost_estimate)
        
        # Update equipment
        equipment.last_maintenance = datetime.now()
        equipment.status = EquipmentStatus.OPERATIONAL
        
        # Add to maintenance history
        history_entry = {
            "date": datetime.now().isoformat(),
            "task_id": task_id,
            "maintenance_type": task.task_type.value,
            "description": task.description,
            "duration_actual": completion_data.get("actual_duration", task.estimated_duration),
            "cost_actual": task.actual_cost,
            "technician": task.assigned_technician,
            "notes": completion_data.get("notes", "")
        }
        
        equipment.maintenance_history.append(history_entry)
        
        # Schedule next maintenance
        self._schedule_next_maintenance(task.equipment_id)
        
        return True
    
    def create_emergency_maintenance(self, equipment_id: str, issue_description: str) -> MaintenanceTask:
        """Create emergency maintenance task"""
        if equipment_id not in self.equipment_registry:
            raise ValueError("Equipment not found")
        
        equipment = self.equipment_registry[equipment_id]
        equipment.status = EquipmentStatus.FAILED
        
        task = MaintenanceTask(
            id=str(uuid.uuid4()),
            equipment_id=equipment_id,
            task_type=MaintenanceType.EMERGENCY,
            priority=Priority.CRITICAL,
            title=f"EMERGENCY: {equipment.name} - {issue_description}",
            description=f"Emergency repair required: {issue_description}",
            estimated_duration=240,  # 4 hours default for emergency
            required_skills=["general_maintenance", "troubleshooting"],
            required_parts=[],
            scheduled_date=datetime.now(),
            assigned_technician=None,
            status="scheduled",
            created_date=datetime.now(),
            completed_date=None,
            cost_estimate=self._estimate_emergency_cost(),
            actual_cost=None
        )
        
        self.maintenance_tasks[task.id] = task
        
        return task
    
    def _estimate_emergency_cost(self) -> float:
        """Estimate emergency maintenance cost"""
        emergency_rate = 125.0  # Higher rate for emergency calls
        base_duration = 4.0  # 4 hours
        parts_estimate = 500.0  # Emergency parts premium
        
        return round((emergency_rate * base_duration) + parts_estimate, 2)
    
    def get_equipment_health_report(self) -> Dict:
        """Generate equipment health and maintenance report"""
        report = {
            "summary": {
                "total_equipment": len(self.equipment_registry),
                "operational": 0,
                "maintenance_due": 0,
                "failed": 0,
                "warranty_expiring": 0
            },
            "equipment_status": [],
            "upcoming_maintenance": [],
            "overdue_maintenance": [],
            "cost_analysis": {
                "total_estimated_costs": 0.0,
                "monthly_maintenance_budget": 0.0,
                "emergency_incidents": 0
            }
        }
        
        now = datetime.now()
        thirty_days = now + timedelta(days=30)
        
        for equipment in self.equipment_registry.values():
            # Status counts
            if equipment.status == EquipmentStatus.OPERATIONAL:
                report["summary"]["operational"] += 1
            elif equipment.status == EquipmentStatus.FAILED:
                report["summary"]["failed"] += 1
            
            # Maintenance due check
            if equipment.next_maintenance and equipment.next_maintenance <= thirty_days:
                report["summary"]["maintenance_due"] += 1
            
            # Warranty expiring check
            if equipment.warranty_expiry and equipment.warranty_expiry <= thirty_days:
                report["summary"]["warranty_expiring"] += 1
            
            # Equipment status details
            report["equipment_status"].append({
                "id": equipment.id,
                "name": equipment.name,
                "type": equipment.equipment_type,
                "status": equipment.status.value,
                "location": equipment.location,
                "next_maintenance": equipment.next_maintenance.isoformat() if equipment.next_maintenance else None,
                "operating_hours": equipment.operating_hours,
                "warranty_status": "active" if equipment.warranty_expiry and equipment.warranty_expiry > now else "expired"
            })
        
        # Maintenance tasks analysis
        total_cost = 0.0
        emergency_count = 0
        
        for task in self.maintenance_tasks.values():
            if task.status == "scheduled":
                total_cost += task.cost_estimate
                
                if task.task_type == MaintenanceType.EMERGENCY:
                    emergency_count += 1
                
                if task.scheduled_date <= thirty_days:
                    report["upcoming_maintenance"].append({
                        "task_id": task.id,
                        "equipment_name": self.equipment_registry[task.equipment_id].name,
                        "scheduled_date": task.scheduled_date.isoformat(),
                        "priority": task.priority.value,
                        "estimated_cost": task.cost_estimate
                    })
                
                if task.scheduled_date < now:
                    report["overdue_maintenance"].append({
                        "task_id": task.id,
                        "equipment_name": self.equipment_registry[task.equipment_id].name,
                        "scheduled_date": task.scheduled_date.isoformat(),
                        "days_overdue": (now - task.scheduled_date).days,
                        "priority": task.priority.value
                    })
        
        report["cost_analysis"]["total_estimated_costs"] = total_cost
        report["cost_analysis"]["monthly_maintenance_budget"] = total_cost / 3  # Quarterly to monthly
        report["cost_analysis"]["emergency_incidents"] = emergency_count
        
        # Sort lists by priority/date
        report["upcoming_maintenance"].sort(key=lambda x: (x["priority"] != "critical", x["scheduled_date"]))
        report["overdue_maintenance"].sort(key=lambda x: x["days_overdue"], reverse=True)
        
        return report
    
    def add_technician(self, technician_data: Dict) -> str:
        """Add technician to the system"""
        technician_id = str(uuid.uuid4())
        
        self.technicians[technician_id] = {
            "name": technician_data["name"],
            "employee_id": technician_data.get("employee_id"),
            "skills": technician_data.get("skills", []),
            "certifications": technician_data.get("certifications", []),
            "contact": technician_data.get("contact", {}),
            "shift_schedule": technician_data.get("shift_schedule", {}),
            "active_tasks": [],
            "created_date": datetime.now().isoformat()
        }
        
        return technician_id
    
    def get_maintenance_analytics(self, period_days: int = 90) -> Dict:
        """Get maintenance analytics and trends"""
        cutoff_date = datetime.now() - timedelta(days=period_days)
        
        analytics = {
            "period_days": period_days,
            "completion_rate": 0.0,
            "average_cost": 0.0,
            "task_type_breakdown": {},
            "equipment_type_breakdown": {},
            "cost_trends": [],
            "efficiency_metrics": {
                "on_time_completion": 0.0,
                "average_duration_variance": 0.0,
                "cost_variance": 0.0
            }
        }
        
        completed_tasks = [
            task for task in self.maintenance_tasks.values()
            if task.status == "completed" and 
               task.completed_date and task.completed_date >= cutoff_date
        ]
        
        total_tasks = len([
            task for task in self.maintenance_tasks.values()
            if task.created_date >= cutoff_date
        ])
        
        if total_tasks > 0:
            analytics["completion_rate"] = len(completed_tasks) / total_tasks
        
        if completed_tasks:
            # Cost analysis
            total_cost = sum(task.actual_cost or task.cost_estimate for task in completed_tasks)
            analytics["average_cost"] = total_cost / len(completed_tasks)
            
            # Task type breakdown
            for task in completed_tasks:
                task_type = task.task_type.value
                analytics["task_type_breakdown"][task_type] = analytics["task_type_breakdown"].get(task_type, 0) + 1
                
                # Equipment type breakdown
                equipment = self.equipment_registry.get(task.equipment_id)
                if equipment:
                    equip_type = equipment.equipment_type
                    analytics["equipment_type_breakdown"][equip_type] = analytics["equipment_type_breakdown"].get(equip_type, 0) + 1
            
            # Efficiency metrics
            on_time_count = 0
            duration_variance_sum = 0
            cost_variance_sum = 0
            
            for task in completed_tasks:
                if task.completed_date <= task.scheduled_date:
                    on_time_count += 1
                
                if task.actual_cost:
                    cost_variance = abs(task.actual_cost - task.cost_estimate) / task.cost_estimate
                    cost_variance_sum += cost_variance
            
            analytics["efficiency_metrics"]["on_time_completion"] = on_time_count / len(completed_tasks)
            analytics["efficiency_metrics"]["cost_variance"] = cost_variance_sum / len(completed_tasks)
        
        return analytics