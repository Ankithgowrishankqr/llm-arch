"""
Query Processor for Vertiport Digital Twin

Orchestrates the complete RAG pipeline and LLM processing for natural language
queries about vertiport operations.
"""

import logging
from typing import Dict, Any, Optional
from datetime import datetime

from .rag_system import VertiportRAGPipeline, create_rag_system
from .llm_client import VertiportLLMClient, create_llm_client, LLMResponse

logger = logging.getLogger(__name__)


class VertiportQueryProcessor:
    """Main query processor that coordinates RAG and LLM components"""
    
    def __init__(self, 
                 rag_pipeline: Optional[VertiportRAGPipeline] = None,
                 llm_client: Optional[VertiportLLMClient] = None):
        
        self.rag_pipeline = rag_pipeline or create_rag_system()
        self.llm_client = llm_client or create_llm_client()
        
        logger.info("Query processor initialized with RAG and LLM components")
    
    def process_query(self, 
                     query: str,
                     simulation_context: Optional[Dict[str, Any]] = None,
                     use_rag: bool = True) -> Dict[str, Any]:
        """Process a natural language query end-to-end"""
        
        start_time = datetime.now()
        
        try:
            # Step 1: RAG processing to get relevant context
            if use_rag:
                rag_result = self.rag_pipeline.process_query(
                    query=query,
                    simulation_context=simulation_context
                )
                
                context_text = rag_result["context_text"]
                query_intent = rag_result["query_intent"]
                
            else:
                context_text = None
                query_intent = {"primary_intent": "general_inquiry"}
            
            # Step 2: Determine if this is a simulation command or information query
            if query_intent["primary_intent"] == "simulation_command":
                response = self._handle_simulation_command(query, simulation_context)
                
            else:
                # Step 3: Generate LLM response with retrieved context
                llm_response = self.llm_client.generate_response(
                    prompt=self._construct_llm_prompt(query, query_intent),
                    context=context_text,
                    max_tokens=200
                )
                
                response = {
                    "response": llm_response.response_text,
                    "confidence": llm_response.confidence_score,
                    "sources": llm_response.sources,
                    "method": "rag_llm"
                }
            
            # Step 4: Add metadata and performance info
            processing_time = (datetime.now() - start_time).total_seconds()
            
            response.update({
                "query": query,
                "intent": query_intent,
                "processing_time_seconds": processing_time,
                "timestamp": datetime.now().isoformat(),
                "rag_used": use_rag,
                "context_available": context_text is not None
            })
            
            logger.info(f"Processed query in {processing_time:.2f}s: {query[:50]}...")
            return response
            
        except Exception as e:
            logger.error(f"Error processing query '{query}': {e}")
            return self._create_error_response(query, str(e))
    
    def _construct_llm_prompt(self, query: str, query_intent: Dict[str, Any]) -> str:
        """Construct an optimized prompt for the LLM"""
        
        # Base prompt template
        prompt = f"""You are a helpful assistant for vertiport operations and eVTOL aircraft management.

User Query: {query}

Please provide a clear, accurate response about vertiport operations. If the query is about:
- Current status: Provide operational metrics and status information
- Procedures: Explain step-by-step operational procedures  
- Performance: Analyze metrics and provide recommendations
- Troubleshooting: Suggest solutions to operational issues

Keep responses concise but informative."""
        
        # Add intent-specific guidance
        intent = query_intent.get("primary_intent", "general_inquiry")
        
        if intent == "status_inquiry":
            prompt += "\n\nFocus on providing current operational status and real-time metrics."
        elif intent == "operational_guidance":
            prompt += "\n\nFocus on procedures, best practices, and regulatory guidelines."
        elif intent == "performance_analysis":
            prompt += "\n\nFocus on analyzing performance metrics and identifying optimization opportunities."
        elif intent == "troubleshooting":
            prompt += "\n\nFocus on diagnosing issues and providing actionable solutions."
        
        return prompt
    
    def _handle_simulation_command(self, 
                                  query: str, 
                                  simulation_context: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Handle queries that require simulation execution"""
        
        # Extract simulation parameters from query (simplified)
        if "delay" in query.lower():
            # This would be passed to the simulation engine
            simulation_result = {
                "scenario": "flight_delay", 
                "impact": {
                    "estimated_passenger_wait_increase": "8.5 minutes",
                    "affected_flights": 3,
                    "charging_utilization_change": "+5%"
                }
            }
        else:
            simulation_result = {"scenario": "general", "impact": {"status": "completed"}}
        
        # Format simulation response
        llm_response = self.llm_client.format_simulation_response(
            query=query,
            simulation_result=simulation_result,
            context=None
        )
        
        return {
            "response": llm_response.response_text,
            "confidence": llm_response.confidence_score,
            "sources": llm_response.sources,
            "simulation_result": simulation_result,
            "method": "simulation_command"
        }
    
    def _create_error_response(self, query: str, error_message: str) -> Dict[str, Any]:
        """Create an error response"""
        
        return {
            "response": "I apologize, but I encountered an issue processing your query. Please try rephrasing your question or contact support if the problem persists.",
            "error": error_message,
            "query": query,
            "confidence": 0.0,
            "sources": [],
            "method": "error_fallback",
            "timestamp": datetime.now().isoformat()
        }
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get status of all query processing components"""
        
        # Get knowledge base stats
        kb_stats = self.rag_pipeline.knowledge_base.get_collection_stats()
        
        return {
            "rag_system": {
                "knowledge_base_docs": kb_stats["total_documents"],
                "categories": list(kb_stats["categories"].keys()),
                "embedding_model": kb_stats["embedding_model"]
            },
            "llm_client": {
                "model_type": self.llm_client.model_type,
                "model_name": self.llm_client.model_name,
                "initialized": self.llm_client.model is not None or self.llm_client.pipeline is not None
            },
            "status": "operational",
            "timestamp": datetime.now().isoformat()
        }
    
    def update_knowledge_base(self, 
                             content: str, 
                             metadata: Dict[str, Any]) -> bool:
        """Add new information to the knowledge base"""
        
        try:
            doc_id = self.rag_pipeline.knowledge_base.add_document(
                content=content,
                metadata=metadata
            )
            logger.info(f"Added document {doc_id} to knowledge base")
            return True
            
        except Exception as e:
            logger.error(f"Failed to update knowledge base: {e}")
            return False


# Convenience function
def create_query_processor() -> VertiportQueryProcessor:
    """Create a complete query processor with all components"""
    return VertiportQueryProcessor()