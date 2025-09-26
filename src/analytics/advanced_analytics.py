"""
Advanced Analytics Engine for Vertiport Operations
Historical trend analysis, predictive modeling, and optimization recommendations
"""

import numpy as np
import pandas as pd
import json
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass
import asyncio

@dataclass
class AnalyticsResult:
    """Analytics result data structure"""
    analysis_type: str
    timestamp: datetime
    results: Dict
    insights: List[str]
    recommendations: List[str]
    confidence: float

class HistoricalAnalyzer:
    """Historical trend analysis for operational metrics"""
    
    def __init__(self):
        self.historical_data = []
        self.analysis_cache = {}
    
    def add_data_point(self, data: Dict):
        """Add data point to historical analysis"""
        data_point = {
            **data,
            'timestamp': datetime.now().isoformat()
        }
        self.historical_data.append(data_point)
        
        # Keep only last 10000 data points
        if len(self.historical_data) > 10000:
            self.historical_data = self.historical_data[-10000:]
    
    def analyze_trends(self, metric: str, period_days: int = 30) -> AnalyticsResult:
        """Analyze trends for a specific metric"""
        try:
            # Filter data for the specified period
            cutoff_date = datetime.now() - timedelta(days=period_days)
            recent_data = [
                d for d in self.historical_data
                if datetime.fromisoformat(d['timestamp']) >= cutoff_date and metric in d
            ]
            
            if len(recent_data) < 10:
                return AnalyticsResult(
                    analysis_type="trend_analysis",
                    timestamp=datetime.now(),
                    results={"error": "Insufficient data for analysis"},
                    insights=["Not enough data points for meaningful analysis"],
                    recommendations=["Collect more data over time"],
                    confidence=0.0
                )
            
            values = [d[metric] for d in recent_data]
            timestamps = [datetime.fromisoformat(d['timestamp']) for d in recent_data]
            
            # Calculate basic statistics
            mean_value = np.mean(values)
            std_value = np.std(values)
            trend_direction = "stable"
            
            # Simple trend detection
            if len(values) >= 5:
                recent_avg = np.mean(values[-5:])
                earlier_avg = np.mean(values[:5])
                
                if recent_avg > earlier_avg * 1.1:
                    trend_direction = "increasing"
                elif recent_avg < earlier_avg * 0.9:
                    trend_direction = "decreasing"
            
            # Identify patterns
            patterns = self._identify_patterns(values, timestamps)
            
            # Generate insights
            insights = []
            if std_value / mean_value > 0.3:
                insights.append(f"{metric} shows high variability (CV: {std_value/mean_value:.2f})")
            
            if trend_direction != "stable":
                insights.append(f"{metric} is trending {trend_direction}")
            
            if patterns["periodic"]:
                insights.append(f"{metric} shows periodic patterns")
            
            # Generate recommendations
            recommendations = []
            if trend_direction == "increasing" and "wait_time" in metric.lower():
                recommendations.append("Consider increasing capacity or optimizing processes")
            elif trend_direction == "decreasing" and "efficiency" in metric.lower():
                recommendations.append("Investigate causes of efficiency decline")
            
            results = {
                "metric": metric,
                "period_days": period_days,
                "data_points": len(values),
                "mean": mean_value,
                "std_deviation": std_value,
                "trend_direction": trend_direction,
                "patterns": patterns,
                "min_value": min(values),
                "max_value": max(values)
            }
            
            return AnalyticsResult(
                analysis_type="trend_analysis",
                timestamp=datetime.now(),
                results=results,
                insights=insights,
                recommendations=recommendations,
                confidence=min(len(values) / 100.0, 1.0)
            )
            
        except Exception as e:
            return AnalyticsResult(
                analysis_type="trend_analysis",
                timestamp=datetime.now(),
                results={"error": str(e)},
                insights=["Analysis failed"],
                recommendations=["Check data quality and format"],
                confidence=0.0
            )
    
    def _identify_patterns(self, values: List[float], timestamps: List[datetime]) -> Dict:
        """Identify patterns in the data"""
        patterns = {
            "periodic": False,
            "seasonal": False,
            "anomalies": []
        }
        
        if len(values) < 24:
            return patterns
        
        # Simple periodic pattern detection
        # Check for daily patterns (assuming hourly data)
        if len(values) >= 24:
            daily_correlation = self._calculate_daily_correlation(values)
            patterns["periodic"] = daily_correlation > 0.7
        
        # Anomaly detection using z-score
        mean_val = np.mean(values)
        std_val = np.std(values)
        
        for i, val in enumerate(values):
            z_score = abs(val - mean_val) / std_val if std_val > 0 else 0
            if z_score > 3:
                patterns["anomalies"].append({
                    "index": i,
                    "value": val,
                    "z_score": z_score,
                    "timestamp": timestamps[i].isoformat()
                })
        
        return patterns
    
    def _calculate_daily_correlation(self, values: List[float]) -> float:
        """Calculate correlation for daily patterns"""
        try:
            if len(values) < 48:
                return 0.0
            
            # Compare first 24 hours with second 24 hours
            first_day = values[:24]
            second_day = values[24:48]
            
            correlation = np.corrcoef(first_day, second_day)[0, 1]
            return correlation if not np.isnan(correlation) else 0.0
        except:
            return 0.0

class PredictiveModelingEngine:
    """Predictive modeling for operational forecasting"""
    
    def __init__(self):
        self.models = {}
        self.training_data = {}
    
    def train_demand_model(self, historical_data: List[Dict]) -> Dict:
        """Train demand forecasting model"""
        if len(historical_data) < 50:
            return {"error": "Insufficient data for training", "model_ready": False}
        
        try:
            # Extract features and targets
            features = []
            targets = []
            
            for data_point in historical_data:
                if 'passenger_count' in data_point and 'hour' in data_point:
                    feature = [
                        data_point.get('hour', 0),
                        data_point.get('day_of_week', 0),
                        data_point.get('weather_score', 50),
                        data_point.get('special_event', 0)
                    ]
                    features.append(feature)
                    targets.append(data_point['passenger_count'])
            
            if len(features) < 10:
                return {"error": "Insufficient feature data", "model_ready": False}
            
            # Simple linear regression model (simplified)
            X = np.array(features)
            y = np.array(targets)
            
            # Calculate mean and coefficients for prediction
            X_mean = np.mean(X, axis=0)
            y_mean = np.mean(y)
            
            # Store model parameters
            self.models['demand'] = {
                'X_mean': X_mean.tolist(),
                'y_mean': y_mean,
                'trained_at': datetime.now().isoformat(),
                'training_size': len(features)
            }
            
            return {
                "model_ready": True,
                "training_samples": len(features),
                "model_type": "linear_regression",
                "features": ["hour", "day_of_week", "weather_score", "special_event"]
            }
            
        except Exception as e:
            return {"error": str(e), "model_ready": False}
    
    def predict_demand(self, prediction_features: Dict) -> Dict:
        """Predict demand based on features"""
        if 'demand' not in self.models:
            return {"error": "Demand model not trained", "prediction": None}
        
        try:
            model = self.models['demand']
            
            # Extract features in the same order as training
            features = [
                prediction_features.get('hour', 12),
                prediction_features.get('day_of_week', 1),
                prediction_features.get('weather_score', 50),
                prediction_features.get('special_event', 0)
            ]
            
            # Simple prediction (improved model would use actual regression)
            base_demand = model['y_mean']
            
            # Apply simple adjustments based on features
            hour_factor = 1.0 + (12 - abs(features[0] - 14)) / 24  # Peak around 2 PM
            day_factor = 0.8 if features[1] in [0, 6] else 1.0  # Weekend factor
            weather_factor = features[2] / 50.0  # Weather impact
            event_factor = 1.5 if features[3] else 1.0  # Special event boost
            
            predicted_demand = base_demand * hour_factor * day_factor * weather_factor * event_factor
            
            # Add confidence based on training data size
            confidence = min(model['training_size'] / 100.0, 0.95)
            
            return {
                "prediction": max(0, predicted_demand),
                "confidence": confidence,
                "factors": {
                    "hour_factor": hour_factor,
                    "day_factor": day_factor,
                    "weather_factor": weather_factor,
                    "event_factor": event_factor
                }
            }
            
        except Exception as e:
            return {"error": str(e), "prediction": None}

class OptimizationEngine:
    """Resource allocation and operational optimization"""
    
    def __init__(self):
        self.optimization_history = []
    
    def optimize_resource_allocation(self, current_state: Dict, constraints: Dict) -> Dict:
        """Optimize resource allocation based on current state and constraints"""
        try:
            # Extract current utilization
            aircraft_utilization = current_state.get('aircraft_utilization', {})
            facility_utilization = current_state.get('facility_utilization', {})
            demand_forecast = current_state.get('demand_forecast', [])
            
            # Calculate optimization recommendations
            recommendations = []
            
            # Aircraft allocation optimization
            if aircraft_utilization:
                avg_utilization = np.mean(list(aircraft_utilization.values()))
                if avg_utilization < 0.6:
                    recommendations.append({
                        "type": "aircraft_allocation",
                        "action": "reduce_active_aircraft",
                        "reason": f"Low average utilization ({avg_utilization:.2f})",
                        "priority": "medium"
                    })
                elif avg_utilization > 0.9:
                    recommendations.append({
                        "type": "aircraft_allocation", 
                        "action": "add_aircraft_or_redistribute",
                        "reason": f"High average utilization ({avg_utilization:.2f})",
                        "priority": "high"
                    })
            
            # Facility optimization
            if facility_utilization:
                bottlenecks = [
                    facility for facility, util in facility_utilization.items()
                    if util > 0.85
                ]
                
                if bottlenecks:
                    recommendations.append({
                        "type": "facility_optimization",
                        "action": "address_bottlenecks",
                        "details": {"bottlenecks": bottlenecks},
                        "reason": "High utilization facilities identified",
                        "priority": "high"
                    })
            
            # Staffing optimization
            if demand_forecast:
                peak_hours = self._identify_peak_hours(demand_forecast)
                recommendations.append({
                    "type": "staffing_optimization",
                    "action": "adjust_staffing_schedule",
                    "details": {"peak_hours": peak_hours},
                    "reason": "Optimize staffing for predicted demand",
                    "priority": "medium"
                })
            
            # Energy optimization
            energy_schedule = self._optimize_energy_usage(current_state)
            if energy_schedule:
                recommendations.append({
                    "type": "energy_optimization",
                    "action": "implement_energy_schedule",
                    "details": energy_schedule,
                    "reason": "Reduce energy costs during off-peak hours",
                    "priority": "low"
                })
            
            optimization_result = {
                "timestamp": datetime.now().isoformat(),
                "recommendations": recommendations,
                "expected_improvement": self._calculate_expected_improvement(recommendations),
                "implementation_complexity": "medium"
            }
            
            self.optimization_history.append(optimization_result)
            
            return optimization_result
            
        except Exception as e:
            return {"error": str(e), "recommendations": []}
    
    def _identify_peak_hours(self, demand_forecast: List) -> List[int]:
        """Identify peak demand hours"""
        if not demand_forecast:
            return []
        
        demand_by_hour = {}
        for forecast in demand_forecast:
            hour = forecast.get('hour', 0)
            demand = forecast.get('demand', 0)
            demand_by_hour[hour] = demand_by_hour.get(hour, 0) + demand
        
        # Find hours with demand > 80th percentile
        threshold = np.percentile(list(demand_by_hour.values()), 80)
        peak_hours = [hour for hour, demand in demand_by_hour.items() if demand >= threshold]
        
        return sorted(peak_hours)
    
    def _optimize_energy_usage(self, current_state: Dict) -> Optional[Dict]:
        """Optimize energy usage schedule"""
        try:
            current_consumption = current_state.get('energy_consumption', 0)
            
            if current_consumption == 0:
                return None
            
            # Simple energy optimization recommendations
            return {
                "off_peak_charging": "Schedule aircraft charging during off-peak hours (10 PM - 6 AM)",
                "hvac_optimization": "Reduce HVAC in unoccupied areas during low-traffic periods",
                "lighting_schedule": "Implement smart lighting based on occupancy",
                "estimated_savings": "15-20% energy cost reduction"
            }
        except:
            return None
    
    def _calculate_expected_improvement(self, recommendations: List[Dict]) -> Dict:
        """Calculate expected improvements from recommendations"""
        improvements = {
            "efficiency_gain": 0.0,
            "cost_reduction": 0.0,
            "capacity_increase": 0.0
        }
        
        for rec in recommendations:
            if rec["type"] == "aircraft_allocation":
                improvements["efficiency_gain"] += 10.0
                improvements["cost_reduction"] += 5.0
            elif rec["type"] == "facility_optimization":
                improvements["capacity_increase"] += 15.0
                improvements["efficiency_gain"] += 8.0
            elif rec["type"] == "energy_optimization":
                improvements["cost_reduction"] += 12.0
        
        return improvements

class PerformanceAnalyzer:
    """Performance analysis and KPI tracking"""
    
    def __init__(self):
        self.kpi_definitions = {
            "operational_efficiency": {"target": 85.0, "unit": "%"},
            "avg_wait_time": {"target": 15.0, "unit": "minutes"},
            "facility_utilization": {"target": 75.0, "unit": "%"},
            "customer_satisfaction": {"target": 4.2, "unit": "score"},
            "energy_efficiency": {"target": 80.0, "unit": "%"},
            "safety_score": {"target": 95.0, "unit": "score"}
        }
    
    def analyze_performance(self, current_metrics: Dict) -> Dict:
        """Analyze current performance against targets"""
        analysis = {
            "overall_score": 0.0,
            "kpi_performance": {},
            "areas_for_improvement": [],
            "achievements": []
        }
        
        total_score = 0
        scored_kpis = 0
        
        for kpi, target_info in self.kpi_definitions.items():
            if kpi in current_metrics:
                current_value = current_metrics[kpi]
                target_value = target_info["target"]
                
                # Calculate performance score (0-100)
                if "wait_time" in kpi:
                    # Lower is better for wait times
                    score = max(0, 100 - ((current_value / target_value) * 100))
                else:
                    # Higher is better for most metrics
                    score = min(100, (current_value / target_value) * 100)
                
                analysis["kpi_performance"][kpi] = {
                    "current": current_value,
                    "target": target_value,
                    "score": score,
                    "status": "above_target" if score >= 100 else "below_target",
                    "unit": target_info["unit"]
                }
                
                total_score += score
                scored_kpis += 1
                
                # Identify areas for improvement or achievements
                if score < 80:
                    analysis["areas_for_improvement"].append({
                        "kpi": kpi,
                        "current": current_value,
                        "target": target_value,
                        "gap": target_value - current_value if "wait_time" not in kpi else current_value - target_value
                    })
                elif score >= 110:
                    analysis["achievements"].append({
                        "kpi": kpi,
                        "current": current_value,
                        "target": target_value,
                        "excellence": "Exceeding target performance"
                    })
        
        analysis["overall_score"] = total_score / max(scored_kpis, 1)
        
        return analysis