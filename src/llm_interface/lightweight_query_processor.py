"""
Lightweight Query Processor for Vertiport Digital Twin

Orchestrates natural language processing without heavy ML dependencies,
using rule-based processing and simple text generation.
"""

import logging
from typing import Dict, Any, Optional, List
from datetime import datetime

from .lightweight_rag import create_lightweight_rag_system, LightweightRAGProcessor
from .simple_llm_client import create_simple_llm_client, SimpleLLMClient, LLMResponse

logger = logging.getLogger(__name__)


class LightweightQueryProcessor:
    """Lightweight query processor for natural language interface"""
    
    def __init__(self, 
                 rag_processor: Optional[LightweightRAGProcessor] = None,
                 llm_client: Optional[SimpleLLMClient] = None):
        
        self.rag_processor = rag_processor or create_lightweight_rag_system()
        self.llm_client = llm_client or create_simple_llm_client()
        
        logger.info("Lightweight query processor initialized")
    
    def process_query(self, 
                     query: str,
                     simulation_context: Optional[Dict[str, Any]] = None,
                     use_rag: bool = True) -> Dict[str, Any]:
        """Process a natural language query end-to-end"""
        
        start_time = datetime.now()
        
        try:
            # Step 1: RAG processing to get relevant context
            if use_rag:
                rag_result = self.rag_processor.process_query(
                    query=query,
                    simulation_context=simulation_context
                )
                
                context_text = rag_result["context_text"]
                query_intent = rag_result["intent"]
                
            else:
                context_text = "General vertiport operations context"
                query_intent = "general_inquiry"
            
            # Step 2: Determine if this is a simulation command or information query
            if query_intent == "simulation_command":
                response = self._handle_simulation_command(query, simulation_context)
            else:
                response = self._handle_information_query(query, query_intent, context_text, simulation_context)
            
            # Step 3: Generate natural language response
            llm_response = self.llm_client.generate_response(
                query=query,
                intent=query_intent,
                context=context_text,
                simulation_data=simulation_context
            )
            
            processing_time = (datetime.now() - start_time).total_seconds()
            
            return {
                "query": query,
                "response": llm_response.text,
                "intent": query_intent,
                "context_used": context_text if use_rag else None,
                "simulation_data": response.get("simulation_data", {}),
                "confidence": llm_response.metadata.get("confidence", 0.7),
                "processing_time_seconds": processing_time,
                "timestamp": datetime.now().isoformat(),
                "status": "success"
            }
            
        except Exception as e:
            logger.error(f"Error processing query '{query}': {e}")
            
            return {
                "query": query,
                "response": f"I apologize, but I encountered an issue processing your query. Could you please rephrase it or try a more specific question about vertiport operations?",
                "intent": "error",
                "error": str(e),
                "status": "error",
                "timestamp": datetime.now().isoformat()
            }
    
    def _handle_simulation_command(self, query: str, simulation_context: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Handle simulation commands and scenario requests"""
        
        # Extract simulation parameters
        params = self.rag_processor.extract_simulation_parameters(query)
        
        # Simulate different scenario types
        if "delay" in query.lower():
            delay_minutes = params.get("delay_minutes", 15)
            affected_flights = params.get("quantity", 12)
            
            simulation_data = {
                "scenario_type": "flight_delay",
                "delay_minutes": delay_minutes,
                "affected_flights": affected_flights,
                "impact": {
                    "passenger_wait_increase": delay_minutes * 0.6,
                    "utilization_change": 5,
                    "efficiency_reduction": delay_minutes * 0.8
                }
            }
        
        elif "capacity" in query.lower() or "load" in query.lower():
            simulation_data = {
                "scenario_type": "capacity_test",
                "passenger_load": params.get("quantity", 150),
                "impact": {
                    "queue_length_change": 8,
                    "wait_time_increase": 3.5,
                    "throughput_impact": "moderate"
                }
            }
        
        else:
            # General scenario
            simulation_data = {
                "scenario_type": "general",
                "parameters": params,
                "impact": {
                    "system_response": "within normal parameters",
                    "operational_impact": "minimal"
                }
            }
        
        return {"simulation_data": simulation_data}
    
    def _handle_information_query(self, 
                                 query: str, 
                                 intent: str, 
                                 context: str,
                                 simulation_context: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Handle information queries about vertiport operations"""
        
        # Extract current operational data
        if simulation_context:
            operational_data = {
                "aircraft_count": simulation_context.get("aircraft_count", 0),
                "passenger_count": simulation_context.get("passenger_count", 0),
                "utilization_stats": simulation_context.get("utilization_stats", {}),
                "metrics": simulation_context.get("metrics", {}),
                "queue_length": simulation_context.get("security_queue_length", 0)
            }
        else:
            # Default operational state
            operational_data = {
                "aircraft_count": 8,
                "passenger_count": 145,
                "utilization_stats": {
                    "charging_pads": {"utilization_rate": 75},
                    "landing_pads": {"utilization_rate": 45},
                    "parking_pads": {"utilization_rate": 60}
                },
                "metrics": {"operational_efficiency": 78},
                "queue_length": 5
            }
        
        return {"simulation_data": operational_data}
    
    def get_supported_queries(self) -> Dict[str, List[str]]:
        """Get examples of supported query types"""
        return {
            "simulation_commands": [
                "Simulate a 15-minute delay for all incoming flights",
                "What if we have a 30-minute delay during peak hours?",
                "Run a scenario with 200 passengers in the terminal"
            ],
            "status_queries": [
                "What is the current aircraft count?",
                "Show me the charging station utilization",
                "How many passengers are waiting in security?",
                "What's the current vertiport status?"
            ],
            "information_requests": [
                "How does aircraft charging work?",
                "Explain the passenger flow process",
                "What are the facility capacity limits?",
                "How is operational efficiency calculated?"
            ],
            "performance_queries": [
                "What are the current wait times?",
                "Show me the operational efficiency metrics",
                "How is throughput performance?",
                "What's the delay impact analysis?"
            ]
        }


def create_lightweight_query_processor() -> LightweightQueryProcessor:
    """Factory function to create a lightweight query processor"""
    return LightweightQueryProcessor()