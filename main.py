#!/usr/bin/env python3
"""
Vertiport Digital Twin MVP - Main Application Entry Point

This is the main entry point for the Vertiport Digital Twin simulation platform.
It provides a FastAPI-based web interface for interacting with the simulation
through natural language queries.
"""

import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, Optional
import os
import logging
import asyncio

# Import simulation components
from src.simulation.engine import VertiportSimulationEngine
from src.simulation.models import VertiportLayout

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Vertiport Digital Twin MVP",
    description="AI-powered digital twin simulation platform for vertiport operations",
    version="1.0.0"
)

# Global simulation engine instance
simulation_engine: Optional[VertiportSimulationEngine] = None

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
        
        # Use the simulation engine to process scenarios
        if "delay" in request.query.lower() or "simulate" in request.query.lower():
            scenario_result = simulation_engine.simulate_scenario(request.query)
            result = f"Simulation complete. {scenario_result.get('impact', {})}"
            simulation_data = scenario_result.get('impact', {})
            
        elif "wait time" in request.query.lower() or "security" in request.query.lower():
            status = simulation_engine.get_current_status()
            avg_wait = status['metrics']['avg_passenger_wait_time_minutes']
            queue_length = status['security_queue_length']
            result = f"Current average passenger wait time: {avg_wait:.1f} minutes. Security queue length: {queue_length}"
            simulation_data = {
                "avg_wait_time_minutes": avg_wait,
                "security_queue_length": queue_length,
                "security_checkpoints": status['vertiport_status']['security_checkpoints']
            }
            
        elif "charging" in request.query.lower() or "utilization" in request.query.lower():
            status = simulation_engine.get_current_status()
            charging_stats = status['vertiport_status']['utilization_stats']['charging_pads']
            result = f"Charging station utilization: {charging_stats['utilization_rate']:.1f}% ({charging_stats['occupied']} of {charging_stats['total']} stations occupied)"
            simulation_data = charging_stats
            
        elif "status" in request.query.lower() or "current" in request.query.lower():
            status = simulation_engine.get_current_status()
            result = f"Vertiport status: {status['aircraft_count']} aircraft, {status['passenger_count']} passengers currently in system"
            simulation_data = status
            
        else:
            # Generic query handling
            status = simulation_engine.get_current_status()
            result = f"Current vertiport operations: {status['aircraft_count']} active aircraft, {status['passenger_count']} passengers in terminal"
            simulation_data = {
                "aircraft_count": status['aircraft_count'],
                "passenger_count": status['passenger_count'],
                "query_processed": True
            }
        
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
    """Initialize simulation engine on startup"""
    global simulation_engine
    
    try:
        # Create vertiport layout
        vertiport = VertiportLayout(name="San Francisco Bay Vertiport")
        
        # Initialize simulation engine
        simulation_engine = VertiportSimulationEngine(vertiport)
        
        # Start simulation
        await simulation_engine.start_simulation()
        
        logger.info("Simulation engine started successfully")
        
    except Exception as e:
        logger.error(f"Failed to start simulation engine: {str(e)}")
        raise

@app.on_event("shutdown")
async def shutdown_event():
    """Clean up simulation engine on shutdown"""
    global simulation_engine
    
    if simulation_engine:
        await simulation_engine.stop_simulation()
        logger.info("Simulation engine stopped")

if __name__ == "__main__":
    # Get port from environment or default to 5000
    port = int(os.getenv("PORT", 5000))
    host = "0.0.0.0"
    
    logger.info(f"Starting Vertiport Digital Twin MVP on {host}:{port}")
    
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=True,
        log_level="info"
    )