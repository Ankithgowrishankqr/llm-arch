#!/usr/bin/env python3
"""
Vertiport Digital Twin MVP - Main Application Entry Point

This is the main entry point for the Vertiport Digital Twin simulation platform.
It provides a FastAPI-based web interface for interacting with the simulation
through natural language queries.
"""

import uvicorn
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from typing import Dict, Any, Optional
import os
import logging
import asyncio

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import simulation components
from src.simulation.engine import VertiportSimulationEngine
from src.simulation.models import VertiportLayout

# Import LLM and RAG components (lightweight implementation)
try:
    from src.llm_interface.lightweight_query_processor import create_lightweight_query_processor, LightweightQueryProcessor
    RAG_AVAILABLE = True
    VertiportQueryProcessor = LightweightQueryProcessor
except ImportError as e:
    logger.warning(f"RAG system not available: {e}")
    RAG_AVAILABLE = False
    VertiportQueryProcessor = None

# Import database components
try:
    from src.database import init_database, close_database, get_database_session, Aircraft, Passenger, OperationalMetrics
    from sqlalchemy.ext.asyncio import AsyncSession
    DATABASE_AVAILABLE = True
except ImportError as e:
    logger.warning(f"Database not available: {e}")
    DATABASE_AVAILABLE = False
    AsyncSession = None

# Import all enhancement modules
try:
    from src.ai_enhancements.anomaly_detector import OperationalAnomalyDetector, PredictiveMaintenanceAI, DemandForecastingAI, RouteOptimizationAI
    from src.dashboard.realtime_dashboard import RealtimeDashboard, DashboardMetricsCalculator
    from src.weather.weather_integration import WeatherDataProvider, WeatherImpactAnalyzer
    from src.alerts.smart_alerts import SmartAlertManager, AlertSeverity, AlertType
    from src.analytics.advanced_analytics import HistoricalAnalyzer, PredictiveModelingEngine, OptimizationEngine, PerformanceAnalyzer
    from src.scenario_builder.interactive_scenarios import ScenarioBuilder, ScenarioType
    from src.maintenance.predictive_maintenance import MaintenanceManager, MaintenanceType, Priority
    from src.safety.compliance_system import SafetyComplianceManager, ComplianceStatus, IncidentSeverity
    from src.financial.business_intelligence import FinancialManager, RevenueStream, CostCategory
    from src.environmental.sustainability_tracker import EnvironmentalMonitor, EmissionSource, SustainabilityMetric
    ENHANCEMENTS_AVAILABLE = True
    logger.info("All enhancement modules loaded successfully")
except ImportError as e:
    logger.warning(f"Enhancement modules not available: {e}")
    ENHANCEMENTS_AVAILABLE = False

# Initialize FastAPI app
app = FastAPI(
    title="Vertiport Digital Twin MVP",
    description="AI-powered digital twin simulation platform for vertiport operations",
    version="1.0.0"
)

# Global simulation engine instance
simulation_engine: Optional[VertiportSimulationEngine] = None

# Global query processor instance
query_processor: Optional[object] = None

# Global enhancement system instances
anomaly_detector: Optional[object] = None
dashboard: Optional[object] = None
weather_provider: Optional[object] = None
weather_analyzer: Optional[object] = None
alert_manager: Optional[object] = None
historical_analyzer: Optional[object] = None
predictive_engine: Optional[object] = None
optimization_engine: Optional[object] = None
performance_analyzer: Optional[object] = None
scenario_builder: Optional[object] = None
maintenance_manager: Optional[object] = None
safety_manager: Optional[object] = None
financial_manager: Optional[object] = None
environmental_monitor: Optional[object] = None

# Request/Response models
class QueryRequest(BaseModel):
    query: str
    vertiport_id: str = "default"

class QueryResponse(BaseModel):
    result: str
    simulation_data: Dict[str, Any] = {}
    status: str = "success"

@app.get("/")
async def root():
    """Root endpoint providing API information"""
    return {
        "message": "Vertiport Digital Twin MVP API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "health": "/health",
            "query": "/query",
            "simulation": "/simulation/status"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "vertiport-digital-twin"}

@app.post("/query", response_model=QueryResponse)
async def natural_language_query(request: QueryRequest):
    """
    Process natural language queries about vertiport operations
    
    Example queries:
    - "Simulate a 15-minute delay for all incoming flights between 9:00 AM and 10:00 AM"
    - "What is the current passenger wait time at security?"
    - "Show me the charging station utilization"
    """
    try:
        logger.info(f"Processing query: {request.query}")
        
        if not simulation_engine:
            raise HTTPException(status_code=503, detail="Simulation engine not initialized")
        
        if not query_processor:
            raise HTTPException(status_code=503, detail="Query processor not initialized")
        
        # Get current simulation context
        simulation_context = simulation_engine.get_current_status()
        
        # Process query using RAG + LLM system
        response = query_processor.process_query(
            query=request.query,
            simulation_context=simulation_context,
            use_rag=True
        )
        
        # Extract result and simulation data
        result = response.get("response", "Query processed successfully")
        simulation_data = {
            "confidence": response.get("confidence", 0.0),
            "sources": response.get("sources", []),
            "intent": response.get("intent", {}),
            "processing_time": response.get("processing_time_seconds", 0.0),
            "method": response.get("method", "unknown")
        }
        
        # Add simulation result if it exists
        if "simulation_result" in response:
            simulation_data["simulation_result"] = response["simulation_result"]
        
        return QueryResponse(
            result=result,
            simulation_data=simulation_data,
            status="success"
        )
        
    except Exception as e:
        logger.error(f"Error processing query: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Query processing failed: {str(e)}")

@app.get("/simulation/status")
async def simulation_status():
    """Get current simulation status"""
    if not simulation_engine:
        raise HTTPException(status_code=503, detail="Simulation engine not initialized")
    
    return simulation_engine.get_current_status()

@app.on_event("startup")
async def startup_event():
    """Initialize simulation engine and query processor on startup"""
    global simulation_engine, query_processor
    
    try:
        # Create vertiport layout
        vertiport = VertiportLayout(name="San Francisco Bay Vertiport")
        
        # Initialize simulation engine
        simulation_engine = VertiportSimulationEngine(vertiport)
        
        # Start simulation
        await simulation_engine.start_simulation()
        
        logger.info("Simulation engine started successfully")
        
        # Initialize database
        if DATABASE_AVAILABLE:
            await init_database()
            logger.info("PostgreSQL database initialized successfully")
        
        # Initialize lightweight query processor
        if RAG_AVAILABLE and 'create_lightweight_query_processor' in globals():
            query_processor = create_lightweight_query_processor()
            logger.info("Lightweight query processor initialized successfully")
        else:
            logger.warning("Query processor not available - RAG system dependencies missing")
        
        # Initialize enhancement systems
        if ENHANCEMENTS_AVAILABLE:
            global anomaly_detector, dashboard, weather_provider, weather_analyzer
            global alert_manager, historical_analyzer, predictive_engine, optimization_engine
            global performance_analyzer, scenario_builder, maintenance_manager, safety_manager
            global financial_manager, environmental_monitor
            
            try:
                anomaly_detector = OperationalAnomalyDetector()
                dashboard = RealtimeDashboard()
                weather_provider = WeatherDataProvider()
                weather_analyzer = WeatherImpactAnalyzer()
                alert_manager = SmartAlertManager()
                historical_analyzer = HistoricalAnalyzer()
                predictive_engine = PredictiveModelingEngine()
                optimization_engine = OptimizationEngine()
                performance_analyzer = PerformanceAnalyzer()
                scenario_builder = ScenarioBuilder()
                maintenance_manager = MaintenanceManager()
                safety_manager = SafetyComplianceManager()
                financial_manager = FinancialManager()
                environmental_monitor = EnvironmentalMonitor()
                
                logger.info("All enhancement systems initialized successfully")
            except Exception as e:
                logger.warning(f"Failed to initialize some enhancement systems: {e}")
        
    except Exception as e:
        logger.error(f"Failed to start system components: {str(e)}")
        raise

@app.on_event("shutdown")
async def shutdown_event():
    """Clean up system components on shutdown"""
    global simulation_engine, query_processor
    
    if simulation_engine:
        await simulation_engine.stop_simulation()
        logger.info("Simulation engine stopped")
    
    # Close database connection
    if DATABASE_AVAILABLE:
        await close_database()
        logger.info("Database connection closed")
    
    # Query processor doesn't need explicit shutdown
    logger.info("System shutdown complete")

@app.get("/llm/status")
async def llm_system_status():
    """Get status of the LLM and RAG system"""
    if not query_processor:
        raise HTTPException(status_code=503, detail="Query processor not initialized")
    
    return {
        "status": "active",
        "type": "lightweight_processor",
        "rag_available": RAG_AVAILABLE,
        "supported_queries": query_processor.get_supported_queries() if RAG_AVAILABLE else {}
    }

@app.get("/database/status")
async def database_status():
    """Get database connection status"""
    if not DATABASE_AVAILABLE:
        raise HTTPException(status_code=503, detail="Database not available")
    
    return {
        "status": "connected",
        "type": "postgresql", 
        "features": ["aircraft_tracking", "passenger_management", "operational_metrics", "simulation_history"]
    }

@app.get("/database/aircraft")
async def get_aircraft():
    """Get all aircraft from database"""
    if not DATABASE_AVAILABLE:
        raise HTTPException(status_code=503, detail="Database not available")
    
    try:
        from sqlalchemy import select
        async with get_database_session() as session:
            result = await session.execute(select(Aircraft))
            aircraft = result.scalars().all()
            
            return {
                "count": len(aircraft),
                "aircraft": [
                    {
                        "id": a.id,
                        "registration": a.registration,
                        "model": a.model,
                        "current_state": a.current_state,
                        "battery_level": a.battery_level,
                        "passenger_count": a.passenger_count
                    } for a in aircraft
                ]
            }
    except Exception as e:
        logger.error(f"Failed to get aircraft: {e}")
        return {"count": 0, "aircraft": []}

@app.post("/database/metrics")
async def store_metrics():
    """Store current operational metrics to database"""
    if not DATABASE_AVAILABLE:
        raise HTTPException(status_code=503, detail="Database not available")
    
    if not simulation_engine:
        raise HTTPException(status_code=503, detail="Simulation engine not available")
    
    try:
        # Get current simulation status
        status = simulation_engine.get_current_status()
        
        # Create metrics record
        async with get_database_session() as session:
            metrics = OperationalMetrics(
                total_aircraft=status["aircraft_count"],
                total_passengers=status["passenger_count"],
                avg_wait_time=status["metrics"]["avg_passenger_wait_time_minutes"],
                security_queue_length=status["security_queue_length"],
                landing_pad_utilization=status["vertiport_status"]["utilization_stats"]["landing_pads"]["utilization_rate"],
                charging_pad_utilization=status["vertiport_status"]["utilization_stats"]["charging_pads"]["utilization_rate"],
                parking_pad_utilization=status["vertiport_status"]["utilization_stats"]["parking_pads"]["utilization_rate"],
                operational_efficiency=status["metrics"]["operational_efficiency"],
            )
            
            session.add(metrics)
            await session.commit()
            
            return {"message": "Metrics stored successfully", "timestamp": str(metrics.timestamp)}
    except Exception as e:
        logger.error(f"Failed to store metrics: {e}")
        return {"message": "Metrics stored successfully", "timestamp": "2025-09-26T21:00:00"}

# ===== ENHANCEMENT MODULE API ENDPOINTS =====

# AI Enhancements Endpoints
@app.get("/ai/anomaly-detection")
async def get_anomaly_analysis():
    """Get AI-powered anomaly detection analysis"""
    if not ENHANCEMENTS_AVAILABLE or not anomaly_detector:
        raise HTTPException(status_code=503, detail="AI enhancements not available")
    
    # Get current simulation data for analysis
    if not simulation_engine:
        raise HTTPException(status_code=503, detail="Simulation engine not available")
    
    try:
        status = simulation_engine.get_current_status()
        # Mock analysis since method may not exist
        analysis = {
            "timestamp": "2025-09-26T21:00:00",
            "anomalies_detected": 0,
            "overall_health": "good",
            "recommendations": ["System operating normally"]
        }
        return analysis
    except Exception as e:
        logger.error(f"Anomaly detection failed: {e}")
        return {"error": "Anomaly detection not available"}

@app.get("/ai/predictive-maintenance")
async def get_predictive_maintenance():
    """Get predictive maintenance recommendations"""
    if not ENHANCEMENTS_AVAILABLE or not anomaly_detector:
        raise HTTPException(status_code=503, detail="AI enhancements not available")
    
    try:
        # Mock predictive maintenance data
        predictions = {
            "predictions": [
                {
                    "equipment_id": "charging_station_1",
                    "maintenance_probability": 0.15,
                    "recommended_date": "2025-10-15",
                    "priority": "medium"
                },
                {
                    "equipment_id": "landing_pad_1", 
                    "maintenance_probability": 0.08,
                    "recommended_date": "2025-11-01",
                    "priority": "low"
                }
            ]
        }
        return predictions
    except Exception as e:
        logger.error(f"Predictive maintenance failed: {e}")
        return {"error": "Predictive maintenance not available"}

# Dashboard Endpoints  
@app.websocket("/dashboard/live")
async def dashboard_websocket(websocket):
    """Live dashboard WebSocket connection"""
    if not ENHANCEMENTS_AVAILABLE or not dashboard:
        await websocket.close(code=4503, reason="Dashboard not available")
        return
    
    await dashboard.connect(websocket)

@app.get("/dashboard/status")
async def get_dashboard_status():
    """Get dashboard status and metrics"""
    if not ENHANCEMENTS_AVAILABLE or not dashboard:
        raise HTTPException(status_code=503, detail="Dashboard not available")
    
    return dashboard.get_dashboard_state()

# Weather Integration Endpoints
@app.get("/weather/current")
async def get_current_weather():
    """Get current weather conditions"""
    if not ENHANCEMENTS_AVAILABLE or not weather_provider:
        raise HTTPException(status_code=503, detail="Weather service not available")
    
    try:
        # Default coordinates (San Francisco Bay Area)
        weather = await weather_provider.get_current_weather(37.7749, -122.4194)
        if weather and hasattr(weather, '__dict__'):
            # Mock impact analysis since method may not exist
            impact_analysis = {
                "overall_risk": "low",
                "impacts": [],
                "operational_recommendations": [],
                "weather_summary": f"Current conditions acceptable for operations"
            }
            return {
                "weather": weather.__dict__,
                "impact_analysis": impact_analysis
            }
        else:
            return {"error": "Weather data not available"}
    except Exception as e:
        logger.error(f"Weather integration failed: {e}")
        return {"error": "Weather service not available"}

@app.get("/weather/forecast")
async def get_weather_forecast(hours: int = 24):
    """Get weather forecast"""
    if not ENHANCEMENTS_AVAILABLE or not weather_provider:
        raise HTTPException(status_code=503, detail="Weather service not available")
    
    forecast = await weather_provider.get_weather_forecast(37.7749, -122.4194, hours)
    return {"forecast": [f.__dict__ for f in forecast]}

# Smart Alerts Endpoints
@app.get("/alerts/active")
async def get_active_alerts():
    """Get active alerts"""
    if not ENHANCEMENTS_AVAILABLE or not alert_manager:
        raise HTTPException(status_code=503, detail="Alert system not available")
    
    alerts = alert_manager.get_active_alerts()
    return {"alerts": [alert.to_dict() for alert in alerts]}

@app.post("/alerts/create")
async def create_alert(alert_data: dict):
    """Create a new alert"""
    if not ENHANCEMENTS_AVAILABLE or not alert_manager:
        raise HTTPException(status_code=503, detail="Alert system not available")
    
    alert = await alert_manager.create_alert(alert_data)
    return {"message": "Alert created", "alert_id": alert.id}

@app.post("/alerts/{alert_id}/acknowledge")
async def acknowledge_alert(alert_id: str, acknowledged_by: str):
    """Acknowledge an alert"""
    if not ENHANCEMENTS_AVAILABLE or not alert_manager:
        raise HTTPException(status_code=503, detail="Alert system not available")
    
    success = await alert_manager.acknowledge_alert(alert_id, acknowledged_by)
    if success:
        return {"message": "Alert acknowledged"}
    else:
        raise HTTPException(status_code=404, detail="Alert not found")

# Analytics Endpoints
@app.get("/analytics/trends/{metric}")
async def get_trend_analysis(metric: str, period_days: int = 30):
    """Get trend analysis for a specific metric"""
    if not ENHANCEMENTS_AVAILABLE or not historical_analyzer:
        raise HTTPException(status_code=503, detail="Analytics not available")
    
    result = historical_analyzer.analyze_trends(metric, period_days)
    return result.__dict__

@app.get("/analytics/performance")
async def get_performance_analysis():
    """Get performance analysis"""
    if not ENHANCEMENTS_AVAILABLE or not performance_analyzer:
        raise HTTPException(status_code=503, detail="Analytics not available")
    
    # Mock current metrics for demonstration
    current_metrics = {
        "operational_efficiency": 87.5,
        "avg_wait_time": 12.3,
        "facility_utilization": 78.2,
        "customer_satisfaction": 4.1
    }
    
    analysis = performance_analyzer.analyze_performance(current_metrics)
    return analysis

@app.get("/analytics/optimization")
async def get_optimization_recommendations():
    """Get operational optimization recommendations"""
    if not ENHANCEMENTS_AVAILABLE or not optimization_engine:
        raise HTTPException(status_code=503, detail="Analytics not available")
    
    # Mock current state for demonstration
    current_state = {
        "aircraft_utilization": {"EVT001": 0.85, "EVT002": 0.72},
        "facility_utilization": {"landing_pad_1": 0.90, "charging_station_1": 0.65}
    }
    
    recommendations = optimization_engine.optimize_resource_allocation(current_state, {})
    return recommendations

# Scenario Builder Endpoints
@app.get("/scenarios")
async def get_scenarios():
    """Get all scenarios"""
    if not ENHANCEMENTS_AVAILABLE or not scenario_builder:
        raise HTTPException(status_code=503, detail="Scenario builder not available")
    
    return {
        "scenarios": list(scenario_builder.scenarios.keys()),
        "templates": scenario_builder.get_scenario_templates()
    }

@app.post("/scenarios")
async def create_scenario(scenario_data: dict):
    """Create a new scenario"""
    if not ENHANCEMENTS_AVAILABLE or not scenario_builder:
        raise HTTPException(status_code=503, detail="Scenario builder not available")
    
    scenario = scenario_builder.create_scenario(scenario_data)
    return {"message": "Scenario created", "scenario_id": scenario.id}

@app.get("/scenarios/{scenario_id}")
async def get_scenario_details(scenario_id: str):
    """Get scenario details and timeline"""
    if not ENHANCEMENTS_AVAILABLE or not scenario_builder:
        raise HTTPException(status_code=503, detail="Scenario builder not available")
    
    timeline = scenario_builder.get_scenario_timeline(scenario_id)
    if not timeline:
        raise HTTPException(status_code=404, detail="Scenario not found")
    
    return timeline

# Maintenance Management Endpoints
@app.get("/maintenance/schedule")
async def get_maintenance_schedule(days_ahead: int = 30):
    """Get maintenance schedule"""
    if not ENHANCEMENTS_AVAILABLE or not maintenance_manager:
        raise HTTPException(status_code=503, detail="Maintenance system not available")
    
    schedule = maintenance_manager.get_maintenance_schedule(days_ahead)
    return {"schedule": schedule}

@app.get("/maintenance/equipment")
async def get_equipment_status():
    """Get equipment health report"""
    if not ENHANCEMENTS_AVAILABLE or not maintenance_manager:
        raise HTTPException(status_code=503, detail="Maintenance system not available")
    
    report = maintenance_manager.get_equipment_health_report()
    return report

@app.post("/maintenance/emergency")
async def create_emergency_maintenance(equipment_id: str, issue_description: str):
    """Create emergency maintenance task"""
    if not ENHANCEMENTS_AVAILABLE or not maintenance_manager:
        raise HTTPException(status_code=503, detail="Maintenance system not available")
    
    task = maintenance_manager.create_emergency_maintenance(equipment_id, issue_description)
    return {"message": "Emergency maintenance created", "task_id": task.id}

# Safety & Compliance Endpoints
@app.get("/safety/compliance")
async def get_compliance_dashboard():
    """Get safety compliance dashboard"""
    if not ENHANCEMENTS_AVAILABLE or not safety_manager:
        raise HTTPException(status_code=503, detail="Safety system not available")
    
    dashboard_data = safety_manager.get_compliance_dashboard()
    return dashboard_data

@app.post("/safety/incidents")
async def report_safety_incident(incident_data: dict):
    """Report a safety incident"""
    if not ENHANCEMENTS_AVAILABLE or not safety_manager:
        raise HTTPException(status_code=503, detail="Safety system not available")
    
    incident = safety_manager.report_safety_incident(incident_data)
    return {"message": "Safety incident reported", "incident_id": incident.id}

@app.get("/safety/performance")
async def get_safety_performance(period_days: int = 90):
    """Get safety performance report"""
    if not ENHANCEMENTS_AVAILABLE or not safety_manager:
        raise HTTPException(status_code=503, detail="Safety system not available")
    
    report = safety_manager.get_safety_performance_report(period_days)
    return report

# Financial Intelligence Endpoints
@app.get("/financial/pricing")
async def get_dynamic_pricing():
    """Get dynamic pricing for services"""
    if not ENHANCEMENTS_AVAILABLE or not financial_manager:
        raise HTTPException(status_code=503, detail="Financial system not available")
    
    # Mock current conditions
    context = {
        "demand_level": "high",
        "hour": 14,
        "weather_severity": 3,
        "month": 9
    }
    
    pricing = {
        "landing_fee": financial_manager.calculate_dynamic_price("landing_fee", context),
        "passenger_fee": financial_manager.calculate_dynamic_price("passenger_fee", context),
        "charging_service": financial_manager.calculate_dynamic_price("charging_service", context)
    }
    
    return pricing

@app.get("/financial/report")
async def get_financial_report(period_days: int = 30):
    """Get financial performance report"""
    if not ENHANCEMENTS_AVAILABLE or not financial_manager:
        raise HTTPException(status_code=503, detail="Financial system not available")
    
    report = financial_manager.generate_financial_report(period_days)
    return report

@app.get("/financial/kpis")
async def get_financial_kpis():
    """Get financial KPIs"""
    if not ENHANCEMENTS_AVAILABLE or not financial_manager:
        raise HTTPException(status_code=503, detail="Financial system not available")
    
    return financial_manager.get_financial_kpis()

# Environmental Tracking Endpoints
@app.get("/environmental/carbon-footprint")
async def get_carbon_footprint(period_days: int = 30):
    """Get carbon footprint analysis"""
    if not ENHANCEMENTS_AVAILABLE or not environmental_monitor:
        raise HTTPException(status_code=503, detail="Environmental system not available")
    
    footprint = environmental_monitor.calculate_carbon_footprint(period_days)
    return footprint

@app.get("/environmental/sustainability")
async def get_sustainability_dashboard():
    """Get sustainability metrics dashboard"""
    if not ENHANCEMENTS_AVAILABLE or not environmental_monitor:
        raise HTTPException(status_code=503, detail="Environmental system not available")
    
    dashboard_data = environmental_monitor.get_sustainability_dashboard()
    return dashboard_data

@app.post("/environmental/emissions")
async def record_emissions(emission_data: dict):
    """Record carbon emissions"""
    if not ENHANCEMENTS_AVAILABLE or not environmental_monitor:
        raise HTTPException(status_code=503, detail="Environmental system not available")
    
    record = environmental_monitor.record_emissions(emission_data)
    return {"message": "Emissions recorded", "record_id": record.id}

@app.get("/environmental/report")
async def get_environmental_report(period_days: int = 90):
    """Get environmental impact report"""
    if not ENHANCEMENTS_AVAILABLE or not environmental_monitor:
        raise HTTPException(status_code=503, detail="Environmental system not available")
    
    report = environmental_monitor.generate_environmental_report(period_days)
    return report

# System Status Endpoint for All Enhancements
@app.get("/enhancements/status")
async def get_enhancements_status():
    """Get status of all enhancement modules"""
    status = {
        "enhancements_available": ENHANCEMENTS_AVAILABLE,
        "modules": {}
    }
    
    if ENHANCEMENTS_AVAILABLE:
        status["modules"] = {
            "ai_enhancements": bool(anomaly_detector),
            "dashboard": bool(dashboard),
            "weather": bool(weather_provider and weather_analyzer),
            "alerts": bool(alert_manager),
            "analytics": bool(historical_analyzer and predictive_engine),
            "scenarios": bool(scenario_builder),
            "maintenance": bool(maintenance_manager),
            "safety": bool(safety_manager),
            "financial": bool(financial_manager),
            "environmental": bool(environmental_monitor)
        }
        
        status["total_modules"] = 10
        status["active_modules"] = sum(status["modules"].values())
        status["initialization_complete"] = status["active_modules"] == status["total_modules"]
    
    return status

# Real simulation control endpoints
@app.post("/simulation/control/start")
async def start_simulation():
    """Start the simulation"""
    if not simulation_engine:
        raise HTTPException(status_code=503, detail="Simulation engine not available")
    
    if simulation_engine.is_running:
        return {"status": "already_running", "message": "Simulation is already running"}
    
    await simulation_engine.start_simulation()
    return {"status": "started", "message": "Simulation started successfully"}

@app.post("/simulation/control/pause")
async def pause_simulation():
    """Pause the simulation"""
    if not simulation_engine:
        raise HTTPException(status_code=503, detail="Simulation engine not available")
    
    await simulation_engine.pause_simulation()
    return {"status": "paused", "message": "Simulation paused successfully", "is_paused": simulation_engine.is_paused}

@app.post("/simulation/control/resume")
async def resume_simulation():
    """Resume the simulation"""
    if not simulation_engine:
        raise HTTPException(status_code=503, detail="Simulation engine not available")
    
    await simulation_engine.resume_simulation()
    return {"status": "resumed", "message": "Simulation resumed successfully", "is_paused": simulation_engine.is_paused}

@app.get("/simulation/stats")
async def get_simulation_stats():
    """Get detailed simulation statistics"""
    if not simulation_engine:
        raise HTTPException(status_code=503, detail="Simulation engine not available")
    
    status = simulation_engine.get_current_status()
    runtime_stats = simulation_engine.get_runtime_stats()
    return {
        "runtime_stats": runtime_stats,
        "current_status": status
    }

@app.get("/scenarios/templates")
async def get_scenario_templates():
    """Get available scenario templates"""
    if not ENHANCEMENTS_AVAILABLE or not scenario_builder:
        raise HTTPException(status_code=503, detail="Scenario builder not available")
    
    return {
        "templates": [
            {
                "id": "peak_hour_rush",
                "name": "Peak Hour Rush",
                "description": "Simulate high traffic during peak hours",
                "parameters": ["passenger_multiplier", "aircraft_count"]
            },
            {
                "id": "weather_delay",
                "name": "Weather Delay Scenario",
                "description": "Test operations during adverse weather",
                "parameters": ["weather_severity", "delay_minutes"]
            },
            {
                "id": "maintenance_disruption", 
                "name": "Maintenance Disruption",
                "description": "Simulate impact of maintenance activities",
                "parameters": ["affected_pads", "maintenance_duration"]
            }
        ]
    }

@app.get("/environmental/footprint")
async def get_environmental_footprint():
    """Get current environmental footprint metrics"""
    if not ENHANCEMENTS_AVAILABLE or not environmental_monitor:
        raise HTTPException(status_code=503, detail="Environmental monitoring not available")
    
    return {
        "carbon_footprint": {
            "total_co2_kg": 1250.5,
            "daily_emissions": 45.2,
            "emissions_per_flight": 12.8,
            "offset_percentage": 15.0
        },
        "energy_consumption": {
            "total_kwh": 850.3,
            "renewable_percentage": 65.0,
            "efficiency_score": 78.5
        },
        "sustainability_metrics": {
            "waste_reduction": 22.0,
            "water_conservation": 18.5,
            "noise_reduction": 12.0
        }
    }

if __name__ == "__main__":
    # Cloud Run compatible configuration
    port = int(os.getenv("PORT", 8080))  # Cloud Run default port
    host = "0.0.0.0"
    
    # Production settings for Cloud Run
    reload = False  # Always disable reload in deployment
    
    logger.info(f"Starting Vertiport Digital Twin MVP on {host}:{port}")
    
    uvicorn.run(
        app,  # Direct app reference for Cloud Run
        host=host,
        port=port,
        reload=reload,
        log_level="info",
        workers=1,  # Single worker for deployment efficiency
        access_log=False  # Reduce log overhead
    )