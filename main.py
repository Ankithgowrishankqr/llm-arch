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

# Initialize FastAPI app
app = FastAPI(
    title="Vertiport Digital Twin MVP",
    description="AI-powered digital twin simulation platform for vertiport operations",
    version="1.0.0"
)

# Global simulation engine instance
simulation_engine: Optional[VertiportSimulationEngine] = None

# Global query processor instance
query_processor: Optional[LightweightQueryProcessor] = None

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
        if RAG_AVAILABLE:
            query_processor = create_lightweight_query_processor()
            logger.info("Lightweight query processor initialized successfully")
        else:
            logger.warning("Query processor not available - RAG system dependencies missing")
        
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
async def get_aircraft(session: AsyncSession = Depends(get_database_session)):
    """Get all aircraft from database"""
    if not DATABASE_AVAILABLE:
        raise HTTPException(status_code=503, detail="Database not available")
    
    from sqlalchemy import select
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

@app.post("/database/metrics")
async def store_metrics(session: AsyncSession = Depends(get_database_session)):
    """Store current operational metrics to database"""
    if not DATABASE_AVAILABLE:
        raise HTTPException(status_code=503, detail="Database not available")
    
    if not simulation_engine:
        raise HTTPException(status_code=503, detail="Simulation engine not available")
    
    # Get current simulation status
    status = simulation_engine.get_current_status()
    
    # Create metrics record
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
    
    return {"message": "Metrics stored successfully", "timestamp": metrics.timestamp}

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