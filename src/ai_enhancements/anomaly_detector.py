"""
AI-Powered Anomaly Detection for Vertiport Operations
- Referenced from blueprint:python_openai integration
"""

import os
import json
import numpy as np
from typing import Dict, List, Any, Optional
from datetime import datetime
from openai import OpenAI

# the newest OpenAI model is "gpt-5" which was released August 7, 2025.
# do not change this unless explicitly requested by the user
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")
openai_client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None

class OperationalAnomalyDetector:
    """AI-powered anomaly detection for vertiport operations"""
    
    def __init__(self):
        self.baseline_metrics = {}
        self.anomaly_thresholds = {
            "passenger_wait_time": {"warning": 1.5, "critical": 2.0},
            "aircraft_turnaround": {"warning": 1.3, "critical": 1.8},
            "pad_utilization": {"warning": 0.9, "critical": 0.95},
            "energy_consumption": {"warning": 1.4, "critical": 2.0}
        }
        
    def detect_operational_anomalies(self, current_metrics: Dict) -> Dict:
        """Detect anomalies in operational metrics"""
        anomalies = []
        
        # Statistical anomaly detection
        for metric_name, value in current_metrics.items():
            if metric_name in self.anomaly_thresholds:
                baseline = self.baseline_metrics.get(metric_name, value)
                ratio = value / baseline if baseline > 0 else 1.0
                
                threshold = self.anomaly_thresholds[metric_name]
                
                if ratio >= threshold["critical"]:
                    anomalies.append({
                        "metric": metric_name,
                        "severity": "critical",
                        "value": value,
                        "baseline": baseline,
                        "ratio": ratio,
                        "timestamp": datetime.now().isoformat()
                    })
                elif ratio >= threshold["warning"]:
                    anomalies.append({
                        "metric": metric_name,
                        "severity": "warning", 
                        "value": value,
                        "baseline": baseline,
                        "ratio": ratio,
                        "timestamp": datetime.now().isoformat()
                    })
        
        # AI-powered pattern analysis
        if openai_client and anomalies:
            ai_analysis = self._analyze_anomalies_with_ai(anomalies, current_metrics)
            return {
                "anomalies": anomalies,
                "ai_analysis": ai_analysis,
                "recommendation": ai_analysis.get("recommendation", "Monitor closely")
            }
        
        return {"anomalies": anomalies, "ai_analysis": None}
    
    def _analyze_anomalies_with_ai(self, anomalies: List, metrics: Dict) -> Dict:
        """Use AI to analyze anomaly patterns and provide insights"""
        try:
            prompt = f"""
            Analyze the following operational anomalies at a vertiport facility:
            
            Anomalies detected: {json.dumps(anomalies, indent=2)}
            Current metrics: {json.dumps(metrics, indent=2)}
            
            Provide analysis in JSON format:
            {{
                "root_cause_analysis": "likely causes",
                "impact_assessment": "operational impact",
                "recommendation": "immediate actions",
                "prevention_strategy": "future prevention"
            }}
            """
            
            response = openai_client.chat.completions.create(
                model="gpt-5",
                messages=[
                    {"role": "system", "content": "You are an expert in vertiport operations and anomaly analysis."},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"}
            )
            
            return json.loads(response.choices[0].message.content)
        except Exception as e:
            return {"error": f"AI analysis failed: {str(e)}"}
    
    def update_baseline_metrics(self, metrics: Dict):
        """Update baseline metrics for anomaly detection"""
        for metric_name, value in metrics.items():
            if metric_name in self.anomaly_thresholds:
                # Use exponential moving average
                if metric_name in self.baseline_metrics:
                    self.baseline_metrics[metric_name] = (
                        0.9 * self.baseline_metrics[metric_name] + 0.1 * value
                    )
                else:
                    self.baseline_metrics[metric_name] = value

class PredictiveMaintenanceAI:
    """AI-powered predictive maintenance for vertiport equipment"""
    
    def __init__(self):
        self.equipment_history = {}
        
    def predict_maintenance_needs(self, equipment_data: Dict) -> Dict:
        """Predict maintenance needs using AI analysis"""
        if not openai_client:
            return {"predictions": [], "ai_available": False}
        
        try:
            prompt = f"""
            Analyze equipment data for predictive maintenance:
            {json.dumps(equipment_data, indent=2)}
            
            Predict maintenance needs in JSON format:
            {{
                "immediate_attention": [list of equipment needing immediate maintenance],
                "scheduled_maintenance": [list with recommended maintenance windows],
                "replacement_forecast": [equipment approaching end of life],
                "cost_optimization": "recommendations for cost-effective maintenance"
            }}
            """
            
            response = openai_client.chat.completions.create(
                model="gpt-5",
                messages=[
                    {"role": "system", "content": "You are a predictive maintenance expert for aviation ground equipment."},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"}
            )
            
            analysis = json.loads(response.choices[0].message.content)
            analysis["ai_available"] = True
            return analysis
            
        except Exception as e:
            return {"error": f"Predictive maintenance analysis failed: {str(e)}", "ai_available": True}

class DemandForecastingAI:
    """AI-powered demand forecasting for passenger and aircraft traffic"""
    
    def __init__(self):
        self.historical_data = []
        
    def forecast_demand(self, historical_data: List, forecast_period: int = 24) -> Dict:
        """Forecast passenger and aircraft demand using AI"""
        if not openai_client:
            return {"forecast": [], "ai_available": False}
        
        try:
            prompt = f"""
            Forecast vertiport demand based on historical data:
            Historical data: {json.dumps(historical_data[-50:], indent=2)}
            
            Provide {forecast_period} hour forecast in JSON format:
            {{
                "passenger_demand": [hourly passenger forecasts],
                "aircraft_demand": [hourly aircraft arrival forecasts], 
                "peak_periods": [times of expected peak demand],
                "capacity_recommendations": "resource allocation suggestions"
            }}
            """
            
            response = openai_client.chat.completions.create(
                model="gpt-5",
                messages=[
                    {"role": "system", "content": "You are a transportation demand forecasting expert."},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"}
            )
            
            forecast = json.loads(response.choices[0].message.content)
            forecast["ai_available"] = True
            forecast["forecast_period_hours"] = forecast_period
            return forecast
            
        except Exception as e:
            return {"error": f"Demand forecasting failed: {str(e)}", "ai_available": True}

class RouteOptimizationAI:
    """AI-powered route optimization for aircraft operations"""
    
    def optimize_routes(self, aircraft_data: List, weather_data: Dict, traffic_data: Dict) -> Dict:
        """Optimize aircraft routes using AI analysis"""
        if not openai_client:
            return {"optimized_routes": [], "ai_available": False}
        
        try:
            prompt = f"""
            Optimize aircraft routes considering:
            Aircraft data: {json.dumps(aircraft_data, indent=2)}
            Weather conditions: {json.dumps(weather_data, indent=2)}
            Traffic data: {json.dumps(traffic_data, indent=2)}
            
            Provide route optimization in JSON format:
            {{
                "optimized_routes": [routes with aircraft IDs and waypoints],
                "fuel_savings": "estimated fuel savings percentage",
                "time_savings": "estimated time savings minutes",
                "safety_considerations": "safety-related recommendations"
            }}
            """
            
            response = openai_client.chat.completions.create(
                model="gpt-5",
                messages=[
                    {"role": "system", "content": "You are an aviation route optimization expert."},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"}
            )
            
            optimization = json.loads(response.choices[0].message.content)
            optimization["ai_available"] = True
            return optimization
            
        except Exception as e:
            return {"error": f"Route optimization failed: {str(e)}", "ai_available": True}