"""
Real-time Dashboard for Vertiport Digital Twin
Provides live visualization of aircraft positions, passenger flows, and metrics
"""

import json
from typing import Dict, List, Any
from datetime import datetime
from fastapi import WebSocket
import asyncio

class RealtimeDashboard:
    """Real-time dashboard manager for vertiport operations"""
    
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.dashboard_data = {
            "aircraft_positions": {},
            "passenger_flow": {},
            "facility_status": {},
            "metrics": {},
            "alerts": []
        }
        
    async def connect(self, websocket: WebSocket):
        """Connect a new dashboard client"""
        await websocket.accept()
        self.active_connections.append(websocket)
        # Send initial dashboard state
        await websocket.send_json({
            "type": "initial_state",
            "data": self.dashboard_data,
            "timestamp": datetime.now().isoformat()
        })
    
    async def disconnect(self, websocket: WebSocket):
        """Disconnect a dashboard client"""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
    
    async def update_aircraft_positions(self, aircraft_data: List[Dict]):
        """Update aircraft positions on dashboard"""
        self.dashboard_data["aircraft_positions"] = {
            aircraft["registration"]: {
                "position": aircraft.get("position", {"x": 0, "y": 0}),
                "status": aircraft["status"],
                "battery_level": aircraft.get("battery_level", 100),
                "passenger_count": aircraft.get("passenger_count", 0),
                "destination": aircraft.get("destination", "Unknown")
            }
            for aircraft in aircraft_data
        }
        
        await self._broadcast_update("aircraft_positions", self.dashboard_data["aircraft_positions"])
    
    async def update_passenger_flow(self, passenger_data: Dict):
        """Update passenger flow visualization"""
        self.dashboard_data["passenger_flow"] = {
            "security_queue": passenger_data.get("security_queue_length", 0),
            "boarding_areas": passenger_data.get("boarding_areas", {}),
            "arrivals": passenger_data.get("arrivals_per_hour", 0),
            "departures": passenger_data.get("departures_per_hour", 0),
            "current_occupancy": passenger_data.get("total_passengers", 0)
        }
        
        await self._broadcast_update("passenger_flow", self.dashboard_data["passenger_flow"])
    
    async def update_facility_status(self, facility_data: Dict):
        """Update facility utilization and status"""
        self.dashboard_data["facility_status"] = {
            "landing_pads": facility_data.get("landing_pads", {}),
            "charging_stations": facility_data.get("charging_stations", {}),
            "parking_areas": facility_data.get("parking_areas", {}),
            "maintenance_bays": facility_data.get("maintenance_bays", {}),
            "overall_utilization": facility_data.get("overall_utilization", 0.0)
        }
        
        await self._broadcast_update("facility_status", self.dashboard_data["facility_status"])
    
    async def update_metrics(self, metrics_data: Dict):
        """Update operational metrics"""
        timestamp = datetime.now().isoformat()
        
        self.dashboard_data["metrics"] = {
            "operational_efficiency": metrics_data.get("operational_efficiency", 0.0),
            "avg_wait_time": metrics_data.get("avg_wait_time", 0.0),
            "throughput": metrics_data.get("throughput", 0),
            "energy_consumption": metrics_data.get("energy_consumption", 0.0),
            "safety_score": metrics_data.get("safety_score", 100.0),
            "timestamp": timestamp
        }
        
        await self._broadcast_update("metrics", self.dashboard_data["metrics"])
    
    async def add_alert(self, alert_data: Dict):
        """Add a new alert to dashboard"""
        alert = {
            "id": f"alert_{datetime.now().timestamp()}",
            "type": alert_data.get("type", "info"),
            "message": alert_data["message"],
            "severity": alert_data.get("severity", "medium"),
            "timestamp": datetime.now().isoformat(),
            "acknowledged": False
        }
        
        self.dashboard_data["alerts"].insert(0, alert)
        # Keep only last 50 alerts
        self.dashboard_data["alerts"] = self.dashboard_data["alerts"][:50]
        
        await self._broadcast_update("new_alert", alert)
    
    async def acknowledge_alert(self, alert_id: str):
        """Acknowledge an alert"""
        for alert in self.dashboard_data["alerts"]:
            if alert["id"] == alert_id:
                alert["acknowledged"] = True
                await self._broadcast_update("alert_acknowledged", {"alert_id": alert_id})
                break
    
    async def _broadcast_update(self, update_type: str, data: Any):
        """Broadcast update to all connected clients"""
        if not self.active_connections:
            return
            
        message = {
            "type": update_type,
            "data": data,
            "timestamp": datetime.now().isoformat()
        }
        
        # Remove disconnected clients
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                disconnected.append(connection)
        
        # Clean up disconnected clients
        for connection in disconnected:
            await self.disconnect(connection)
    
    def get_dashboard_state(self) -> Dict:
        """Get current dashboard state"""
        return {
            "data": self.dashboard_data,
            "connected_clients": len(self.active_connections),
            "last_update": datetime.now().isoformat()
        }

class DashboardMetricsCalculator:
    """Calculate dashboard-specific metrics and visualizations"""
    
    @staticmethod
    def calculate_utilization_heatmap(facility_data: Dict) -> Dict:
        """Calculate facility utilization heatmap data"""
        heatmap = {}
        
        for facility_type, facilities in facility_data.items():
            if isinstance(facilities, dict):
                for facility_id, status in facilities.items():
                    if isinstance(status, dict) and "utilization" in status:
                        heatmap[f"{facility_type}_{facility_id}"] = {
                            "utilization": status["utilization"],
                            "color_intensity": min(status["utilization"] * 100, 100),
                            "status": status.get("status", "operational")
                        }
        
        return heatmap
    
    @staticmethod
    def calculate_traffic_flow_vectors(aircraft_data: List[Dict]) -> List[Dict]:
        """Calculate traffic flow vectors for visualization"""
        vectors = []
        
        for aircraft in aircraft_data:
            if "position" in aircraft and "destination" in aircraft:
                vectors.append({
                    "aircraft_id": aircraft["registration"],
                    "start_position": aircraft["position"],
                    "destination": aircraft.get("destination_position", {"x": 0, "y": 0}),
                    "speed": aircraft.get("speed", 0),
                    "direction": aircraft.get("heading", 0),
                    "status": aircraft["status"]
                })
        
        return vectors
    
    @staticmethod
    def generate_performance_charts_data(metrics_history: List[Dict]) -> Dict:
        """Generate data for performance charts"""
        if not metrics_history:
            return {"timestamps": [], "metrics": {}}
        
        timestamps = [m.get("timestamp", "") for m in metrics_history]
        
        chart_data = {
            "timestamps": timestamps,
            "metrics": {
                "efficiency": [m.get("operational_efficiency", 0) for m in metrics_history],
                "wait_times": [m.get("avg_wait_time", 0) for m in metrics_history],
                "throughput": [m.get("throughput", 0) for m in metrics_history],
                "energy": [m.get("energy_consumption", 0) for m in metrics_history]
            }
        }
        
        return chart_data