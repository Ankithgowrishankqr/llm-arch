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
from typing import Dict, Any
import os
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Vertiport Digital Twin MVP",
    description="AI-powered digital twin simulation platform for vertiport operations",
    version="1.0.0"
)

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
        
        # Placeholder for MVP - will be replaced with actual LLM and simulation integration
        if "delay" in request.query.lower():
            result = "Simulated 15-minute delay scenario: Average passenger wait time increased by 8.5 minutes. Charging station utilization remained at 85%."
            simulation_data = {
                "avg_passenger_wait_time": "8.5 minutes increase",
                "charging_station_utilization": "85%",
                "affected_flights": 12
            }
        elif "wait time" in request.query.lower():
            result = "Current average passenger wait time at security: 4.2 minutes"
            simulation_data = {
                "security_wait_time": "4.2 minutes",
                "queue_length": 15,
                "processing_rate": "2.1 passengers/minute"
            }
        elif "charging" in request.query.lower():
            result = "Charging station utilization: 85% (17 of 20 stations occupied)"
            simulation_data = {
                "total_stations": 20,
                "occupied_stations": 17,
                "utilization_rate": "85%",
                "avg_charging_time": "35 minutes"
            }
        else:
            result = f"Processed query: '{request.query}'. Simulation analysis complete."
            simulation_data = {"query_type": "general", "status": "processed"}
        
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
    return {
        "simulation_active": True,
        "vertiport_id": "default",
        "aircraft_count": 8,
        "passenger_count": 145,
        "charging_stations": {
            "total": 20,
            "occupied": 17,
            "available": 3
        },
        "landing_pads": {
            "total": 6,
            "occupied": 2,
            "available": 4
        }
    }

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