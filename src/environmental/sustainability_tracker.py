"""
Environmental Impact Tracking and Sustainability System
Carbon footprint tracking, noise monitoring, sustainability metrics, and green operations
"""

import json
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from enum import Enum
import uuid

class EmissionSource(Enum):
    """Sources of carbon emissions"""
    AIRCRAFT_OPERATIONS = "aircraft_operations"
    GROUND_VEHICLES = "ground_vehicles"
    BUILDING_ENERGY = "building_energy"
    LIGHTING = "lighting"
    HVAC = "hvac"
    CHARGING_STATIONS = "charging_stations"
    WASTE = "waste"
    WATER_TREATMENT = "water_treatment"

class SustainabilityMetric(Enum):
    """Sustainability metrics"""
    CARBON_FOOTPRINT = "carbon_footprint"
    ENERGY_EFFICIENCY = "energy_efficiency"
    RENEWABLE_ENERGY = "renewable_energy"
    WASTE_REDUCTION = "waste_reduction"
    WATER_CONSERVATION = "water_conservation"
    NOISE_POLLUTION = "noise_pollution"
    AIR_QUALITY = "air_quality"

@dataclass
class EmissionRecord:
    """Carbon emission record"""
    id: str
    timestamp: datetime
    source: EmissionSource
    amount_kg_co2: float
    activity_description: str
    aircraft_id: Optional[str] = None
    energy_kwh: Optional[float] = None
    fuel_liters: Optional[float] = None
    calculation_method: str = "estimated"

@dataclass
class NoiseRecord:
    """Noise monitoring record"""
    id: str
    timestamp: datetime
    location: str
    decibel_level: float
    duration_minutes: float
    source_type: str
    weather_conditions: Dict
    aircraft_id: Optional[str] = None

class EnvironmentalMonitor:
    """Environmental impact monitoring and sustainability tracking system"""
    
    def __init__(self):
        self.emission_records: List[EmissionRecord] = []
        self.noise_records: List[NoiseRecord] = []
        self.sustainability_targets: Dict[str, Dict] = {}
        self.green_initiatives: Dict[str, Dict] = {}
        
        # Initialize sustainability targets and baselines
        self._initialize_sustainability_targets()
        self._initialize_green_initiatives()
        
        # Emission factors (kg CO2 per unit)
        self.emission_factors = {
            "electricity_kwh": 0.4,           # kg CO2 per kWh (grid average)
            "jet_fuel_liter": 2.56,           # kg CO2 per liter jet fuel
            "diesel_liter": 2.68,             # kg CO2 per liter diesel
            "natural_gas_m3": 1.96,           # kg CO2 per cubic meter natural gas
            "aviation_gasoline_liter": 2.31,  # kg CO2 per liter avgas
            "electric_vehicle_km": 0.05,     # kg CO2 per km for electric vehicles
            "waste_kg": 0.5                   # kg CO2 per kg waste (landfill methane)
        }
    
    def _initialize_sustainability_targets(self):
        """Initialize sustainability targets for the vertiport"""
        current_year = datetime.now().year
        
        self.sustainability_targets = {
            "carbon_neutral": {
                "target_year": current_year + 5,
                "baseline_year": current_year,
                "baseline_emissions_kg": 500000,  # 500 tons CO2 annually
                "reduction_target_percentage": 100,
                "interim_targets": {
                    current_year + 1: 20,  # 20% reduction
                    current_year + 2: 40,  # 40% reduction
                    current_year + 3: 60,  # 60% reduction
                    current_year + 4: 80   # 80% reduction
                }
            },
            "renewable_energy": {
                "target_percentage": 100,
                "current_percentage": 25,
                "target_year": current_year + 3,
                "target_capacity_mw": 5.0
            },
            "waste_reduction": {
                "target_percentage": 75,
                "baseline_kg_annual": 50000,
                "target_year": current_year + 2,
                "recycling_target": 90
            },
            "water_conservation": {
                "reduction_target_percentage": 30,
                "baseline_liters_annual": 2000000,
                "target_year": current_year + 3,
                "rainwater_collection_target": 500000
            },
            "noise_reduction": {
                "max_daytime_db": 70,
                "max_nighttime_db": 55,
                "community_buffer_distance": 1000,  # meters
                "target_compliance_percentage": 95
            }
        }
    
    def _initialize_green_initiatives(self):
        """Initialize green initiatives and programs"""
        self.green_initiatives = {
            "solar_panel_installation": {
                "status": "in_progress",
                "capacity_mw": 3.0,
                "expected_completion": (datetime.now() + timedelta(days=180)).isoformat(),
                "expected_co2_reduction_annual": 12000,  # kg CO2
                "cost": 850000
            },
            "led_lighting_upgrade": {
                "status": "completed",
                "completion_date": (datetime.now() - timedelta(days=60)).isoformat(),
                "energy_savings_kwh_annual": 150000,
                "co2_reduction_annual": 60000,  # kg CO2
                "cost": 120000
            },
            "electric_ground_vehicles": {
                "status": "planned",
                "planned_start": (datetime.now() + timedelta(days=90)).isoformat(),
                "vehicle_count": 12,
                "expected_co2_reduction_annual": 8000,  # kg CO2
                "cost": 480000
            },
            "waste_recycling_program": {
                "status": "active",
                "start_date": (datetime.now() - timedelta(days=365)).isoformat(),
                "current_recycling_rate": 65,  # percentage
                "target_recycling_rate": 85,
                "co2_reduction_annual": 5000  # kg CO2
            },
            "rainwater_harvesting": {
                "status": "design_phase",
                "capacity_liters": 500000,
                "expected_start": (datetime.now() + timedelta(days=120)).isoformat(),
                "water_savings_annual": 300000,  # liters
                "cost": 75000
            }
        }
    
    def record_emissions(self, emission_data: Dict) -> EmissionRecord:
        """Record carbon emissions from various sources"""
        # Calculate CO2 emissions based on activity
        co2_amount = self._calculate_co2_emissions(emission_data)
        
        record = EmissionRecord(
            id=str(uuid.uuid4()),
            timestamp=datetime.fromisoformat(emission_data.get("timestamp", datetime.now().isoformat())),
            source=EmissionSource(emission_data["source"]),
            amount_kg_co2=co2_amount,
            activity_description=emission_data["activity_description"],
            aircraft_id=emission_data.get("aircraft_id"),
            energy_kwh=emission_data.get("energy_kwh"),
            fuel_liters=emission_data.get("fuel_liters"),
            calculation_method=emission_data.get("calculation_method", "estimated")
        )
        
        self.emission_records.append(record)
        return record
    
    def _calculate_co2_emissions(self, emission_data: Dict) -> float:
        """Calculate CO2 emissions based on activity data"""
        source = emission_data["source"]
        co2_amount = 0.0
        
        if source == "aircraft_operations":
            if "fuel_liters" in emission_data:
                fuel_type = emission_data.get("fuel_type", "jet_fuel")
                factor = self.emission_factors.get(f"{fuel_type}_liter", 2.56)
                co2_amount = emission_data["fuel_liters"] * factor
            elif "flight_distance_km" in emission_data:
                # Estimate based on distance (simplified)
                co2_amount = emission_data["flight_distance_km"] * 0.25  # kg CO2 per km
        
        elif source == "building_energy":
            if "energy_kwh" in emission_data:
                energy_type = emission_data.get("energy_type", "electricity")
                factor = self.emission_factors.get(f"{energy_type}_kwh", 0.4)
                co2_amount = emission_data["energy_kwh"] * factor
        
        elif source == "ground_vehicles":
            if "fuel_liters" in emission_data:
                fuel_type = emission_data.get("fuel_type", "diesel")
                factor = self.emission_factors.get(f"{fuel_type}_liter", 2.68)
                co2_amount = emission_data["fuel_liters"] * factor
            elif "distance_km" in emission_data:
                vehicle_type = emission_data.get("vehicle_type", "electric")
                factor = self.emission_factors.get(f"{vehicle_type}_vehicle_km", 0.05)
                co2_amount = emission_data["distance_km"] * factor
        
        elif source == "waste":
            if "waste_kg" in emission_data:
                co2_amount = emission_data["waste_kg"] * self.emission_factors["waste_kg"]
        
        return round(co2_amount, 2)
    
    def record_noise_measurement(self, noise_data: Dict) -> NoiseRecord:
        """Record noise monitoring measurement"""
        record = NoiseRecord(
            id=str(uuid.uuid4()),
            timestamp=datetime.fromisoformat(noise_data.get("timestamp", datetime.now().isoformat())),
            location=noise_data["location"],
            decibel_level=noise_data["decibel_level"],
            duration_minutes=noise_data.get("duration_minutes", 1.0),
            source_type=noise_data["source_type"],
            weather_conditions=noise_data.get("weather_conditions", {}),
            aircraft_id=noise_data.get("aircraft_id")
        )
        
        self.noise_records.append(record)
        return record
    
    def calculate_carbon_footprint(self, period_days: int = 30) -> Dict:
        """Calculate carbon footprint for specified period"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=period_days)
        
        # Filter emissions for period
        period_emissions = [
            record for record in self.emission_records
            if start_date <= record.timestamp <= end_date
        ]
        
        footprint = {
            "period": {
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat(),
                "period_days": period_days
            },
            "total_emissions_kg_co2": 0.0,
            "emissions_by_source": {},
            "daily_average": 0.0,
            "annual_projection": 0.0,
            "comparison_to_targets": {}
        }
        
        # Calculate emissions by source
        for record in period_emissions:
            source = record.source.value
            footprint["emissions_by_source"][source] = footprint["emissions_by_source"].get(source, 0.0) + record.amount_kg_co2
            footprint["total_emissions_kg_co2"] += record.amount_kg_co2
        
        # Calculate averages and projections
        if period_days > 0:
            footprint["daily_average"] = footprint["total_emissions_kg_co2"] / period_days
            footprint["annual_projection"] = footprint["daily_average"] * 365
        
        # Compare to targets
        target = self.sustainability_targets.get("carbon_neutral")
        if target:
            current_year = datetime.now().year
            target_reduction = target["interim_targets"].get(current_year, 0)
            target_emissions = target["baseline_emissions_kg"] * (1 - target_reduction / 100)
            
            footprint["comparison_to_targets"] = {
                "target_annual_emissions": target_emissions,
                "projected_annual_emissions": footprint["annual_projection"],
                "on_track": footprint["annual_projection"] <= target_emissions,
                "reduction_needed_percentage": max(0, ((footprint["annual_projection"] - target_emissions) / target_emissions) * 100) if target_emissions > 0 else 0
            }
        
        return footprint
    
    def analyze_noise_compliance(self, period_days: int = 7) -> Dict:
        """Analyze noise compliance with regulations"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=period_days)
        
        # Filter noise records for period
        period_noise = [
            record for record in self.noise_records
            if start_date <= record.timestamp <= end_date
        ]
        
        targets = self.sustainability_targets["noise_reduction"]
        
        analysis = {
            "period": {
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat(),
                "period_days": period_days
            },
            "measurements": len(period_noise),
            "compliance": {
                "daytime_violations": 0,
                "nighttime_violations": 0,
                "total_violations": 0,
                "compliance_rate": 0.0
            },
            "statistics": {
                "average_decibel": 0.0,
                "max_decibel": 0.0,
                "min_decibel": 0.0
            },
            "by_location": {},
            "violations": []
        }
        
        if not period_noise:
            return analysis
        
        # Analyze measurements
        decibel_levels = [record.decibel_level for record in period_noise]
        analysis["statistics"]["average_decibel"] = sum(decibel_levels) / len(decibel_levels)
        analysis["statistics"]["max_decibel"] = max(decibel_levels)
        analysis["statistics"]["min_decibel"] = min(decibel_levels)
        
        # Check compliance
        violations = 0
        for record in period_noise:
            hour = record.timestamp.hour
            is_nighttime = hour < 7 or hour > 22
            
            limit = targets["max_nighttime_db"] if is_nighttime else targets["max_daytime_db"]
            
            if record.decibel_level > limit:
                violations += 1
                if is_nighttime:
                    analysis["compliance"]["nighttime_violations"] += 1
                else:
                    analysis["compliance"]["daytime_violations"] += 1
                
                analysis["violations"].append({
                    "timestamp": record.timestamp.isoformat(),
                    "location": record.location,
                    "measured_db": record.decibel_level,
                    "limit_db": limit,
                    "excess_db": record.decibel_level - limit,
                    "time_period": "nighttime" if is_nighttime else "daytime",
                    "aircraft_id": record.aircraft_id
                })
            
            # Location breakdown
            location = record.location
            if location not in analysis["by_location"]:
                analysis["by_location"][location] = {
                    "measurements": 0,
                    "average_db": 0.0,
                    "violations": 0
                }
            
            loc_data = analysis["by_location"][location]
            loc_data["measurements"] += 1
            loc_data["average_db"] = ((loc_data["average_db"] * (loc_data["measurements"] - 1)) + record.decibel_level) / loc_data["measurements"]
            if record.decibel_level > limit:
                loc_data["violations"] += 1
        
        analysis["compliance"]["total_violations"] = violations
        analysis["compliance"]["compliance_rate"] = ((len(period_noise) - violations) / len(period_noise)) * 100 if period_noise else 100
        
        return analysis
    
    def get_sustainability_dashboard(self) -> Dict:
        """Get comprehensive sustainability dashboard"""
        current_year = datetime.now().year
        
        dashboard = {
            "overview": {
                "carbon_footprint_ytd": 0.0,
                "renewable_energy_percentage": 0.0,
                "waste_recycling_rate": 0.0,
                "water_conservation_rate": 0.0,
                "noise_compliance_rate": 0.0,
                "overall_sustainability_score": 0.0
            },
            "target_progress": {},
            "green_initiatives_status": {},
            "environmental_impact": {},
            "recommendations": []
        }
        
        # Calculate YTD carbon footprint
        year_start = datetime(current_year, 1, 1)
        ytd_emissions = sum(
            record.amount_kg_co2 for record in self.emission_records
            if record.timestamp >= year_start
        )
        dashboard["overview"]["carbon_footprint_ytd"] = ytd_emissions
        
        # Target progress analysis
        for target_name, target_data in self.sustainability_targets.items():
            if target_name == "carbon_neutral":
                target_emissions = target_data["baseline_emissions_kg"] * (1 - target_data["interim_targets"].get(current_year, 0) / 100)
                progress_percentage = max(0, ((target_emissions - ytd_emissions) / target_emissions) * 100) if target_emissions > 0 else 100
                
                dashboard["target_progress"]["carbon_neutral"] = {
                    "target_emissions": target_emissions,
                    "actual_emissions": ytd_emissions,
                    "progress_percentage": min(100, progress_percentage),
                    "on_track": ytd_emissions <= target_emissions
                }
            
            elif target_name == "renewable_energy":
                current_percentage = target_data["current_percentage"]
                target_percentage = target_data["target_percentage"]
                
                dashboard["target_progress"]["renewable_energy"] = {
                    "current_percentage": current_percentage,
                    "target_percentage": target_percentage,
                    "progress_percentage": (current_percentage / target_percentage) * 100,
                    "on_track": current_percentage >= target_percentage * 0.8  # 80% of target
                }
                dashboard["overview"]["renewable_energy_percentage"] = current_percentage
        
        # Green initiatives status
        for initiative_name, initiative_data in self.green_initiatives.items():
            dashboard["green_initiatives_status"][initiative_name] = {
                "status": initiative_data["status"],
                "co2_reduction_annual": initiative_data.get("co2_reduction_annual", 0),
                "cost": initiative_data.get("cost", 0),
                "completion_percentage": self._calculate_initiative_completion(initiative_data)
            }
        
        # Environmental impact calculations
        dashboard["environmental_impact"] = {
            "emissions_per_aircraft_operation": ytd_emissions / 1000 if ytd_emissions > 0 else 0,  # Assuming 1000 operations YTD
            "noise_complaints_ytd": len([r for r in self.noise_records if r.timestamp >= year_start and r.decibel_level > 70]),
            "energy_intensity": ytd_emissions / 100000,  # kg CO2 per 100k passengers (estimated)
            "waste_diverted_from_landfill": self.green_initiatives["waste_recycling_program"]["current_recycling_rate"]
        }
        
        # Calculate overall sustainability score
        scores = []
        carbon_score = max(0, 100 - (ytd_emissions / 5000))  # Score out of 100
        renewable_score = dashboard["overview"]["renewable_energy_percentage"]
        waste_score = self.green_initiatives["waste_recycling_program"]["current_recycling_rate"]
        
        scores.extend([carbon_score, renewable_score, waste_score])
        dashboard["overview"]["overall_sustainability_score"] = sum(scores) / len(scores) if scores else 0
        
        # Generate recommendations
        if ytd_emissions > self.sustainability_targets["carbon_neutral"]["baseline_emissions_kg"] * 0.5:
            dashboard["recommendations"].append({
                "category": "emissions",
                "priority": "high",
                "title": "Accelerate Emission Reduction",
                "description": "Carbon emissions are above target. Consider accelerating green initiatives."
            })
        
        if dashboard["overview"]["renewable_energy_percentage"] < 50:
            dashboard["recommendations"].append({
                "category": "energy",
                "priority": "medium",
                "title": "Increase Renewable Energy",
                "description": "Expand solar panel installation or consider wind energy options."
            })
        
        return dashboard
    
    def _calculate_initiative_completion(self, initiative_data: Dict) -> float:
        """Calculate completion percentage for green initiative"""
        status = initiative_data["status"]
        
        if status == "completed":
            return 100.0
        elif status == "in_progress":
            return 65.0  # Estimated based on status
        elif status == "design_phase":
            return 25.0
        elif status == "planned":
            return 10.0
        else:
            return 0.0
    
    def generate_environmental_report(self, period_days: int = 90) -> Dict:
        """Generate comprehensive environmental impact report"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=period_days)
        
        report = {
            "report_metadata": {
                "period": {
                    "start_date": start_date.isoformat(),
                    "end_date": end_date.isoformat(),
                    "period_days": period_days
                },
                "generated_at": datetime.now().isoformat(),
                "report_type": "environmental_impact_assessment"
            },
            "executive_summary": {},
            "carbon_footprint": self.calculate_carbon_footprint(period_days),
            "noise_analysis": self.analyze_noise_compliance(period_days),
            "sustainability_metrics": {},
            "regulatory_compliance": {},
            "improvement_recommendations": [],
            "appendices": {
                "emission_factors_used": self.emission_factors,
                "targets_reference": self.sustainability_targets
            }
        }
        
        # Executive summary
        total_emissions = report["carbon_footprint"]["total_emissions_kg_co2"]
        compliance_rate = report["noise_analysis"]["compliance"]["compliance_rate"]
        
        report["executive_summary"] = {
            "total_co2_emissions_kg": total_emissions,
            "daily_average_emissions": total_emissions / period_days if period_days > 0 else 0,
            "noise_compliance_rate": compliance_rate,
            "overall_environmental_performance": "Good" if compliance_rate > 90 and total_emissions < 10000 else "Needs Improvement",
            "key_environmental_risks": []
        }
        
        # Identify key risks
        if compliance_rate < 80:
            report["executive_summary"]["key_environmental_risks"].append("Noise pollution non-compliance")
        
        if total_emissions > 15000:
            report["executive_summary"]["key_environmental_risks"].append("High carbon emissions")
        
        # Sustainability metrics
        renewable_target = self.sustainability_targets["renewable_energy"]
        report["sustainability_metrics"] = {
            "renewable_energy_progress": {
                "current_percentage": renewable_target["current_percentage"],
                "target_percentage": renewable_target["target_percentage"],
                "gap": renewable_target["target_percentage"] - renewable_target["current_percentage"]
            },
            "waste_management": {
                "recycling_rate": self.green_initiatives["waste_recycling_program"]["current_recycling_rate"],
                "target_rate": self.green_initiatives["waste_recycling_program"]["target_recycling_rate"]
            },
            "green_initiatives_progress": len([i for i in self.green_initiatives.values() if i["status"] in ["completed", "active"]])
        }
        
        # Generate improvement recommendations
        if total_emissions > 10000:
            report["improvement_recommendations"].append({
                "category": "emissions_reduction",
                "priority": "high",
                "recommendation": "Implement aggressive emission reduction program",
                "expected_impact": "30-40% emission reduction",
                "timeline": "12 months"
            })
        
        if compliance_rate < 90:
            report["improvement_recommendations"].append({
                "category": "noise_management",
                "priority": "high",
                "recommendation": "Enhance noise monitoring and implement quieter operational procedures",
                "expected_impact": "95%+ noise compliance",
                "timeline": "6 months"
            })
        
        return report