"""
RAG (Retrieval-Augmented Generation) System for Vertiport Digital Twin

This module implements the RAG pipeline with vector database for grounding
LLM responses in verifiable vertiport operational data and guidelines.
"""

import logging
import json
import os
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
import numpy as np

logger = logging.getLogger(__name__)


class VertiportKnowledgeBase:
    """Manages the vector database and knowledge base for vertiport operations"""
    
    def __init__(self, 
                 collection_name: str = "vertiport_knowledge",
                 embedding_model: str = "all-MiniLM-L6-v2",
                 persist_directory: str = "./data/chromadb"):
        
        self.collection_name = collection_name
        self.embedding_model_name = embedding_model
        self.persist_directory = persist_directory
        
        # Initialize ChromaDB
        self.client = chromadb.PersistentClient(
            path=persist_directory,
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Initialize embedding model
        self.embedding_model = SentenceTransformer(embedding_model)
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"description": "Vertiport operational knowledge base"}
        )
        
        logger.info(f"Initialized knowledge base with {self.collection.count()} documents")
    
    def add_document(self, 
                    content: str, 
                    metadata: Dict[str, Any], 
                    doc_id: Optional[str] = None) -> str:
        """Add a document to the knowledge base"""
        
        if doc_id is None:
            doc_id = f"doc_{datetime.now().timestamp()}_{len(content)}"
        
        # Generate embedding
        embedding = self.embedding_model.encode(content).tolist()
        
        # Add to collection
        self.collection.add(
            documents=[content],
            embeddings=[embedding],
            metadatas=[metadata],
            ids=[doc_id]
        )
        
        logger.debug(f"Added document {doc_id} to knowledge base")
        return doc_id
    
    def search_relevant_docs(self, 
                           query: str, 
                           n_results: int = 5,
                           filter_metadata: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Search for relevant documents using semantic similarity"""
        
        # Generate query embedding
        query_embedding = self.embedding_model.encode(query).tolist()
        
        # Search the collection
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=filter_metadata,
            include=["documents", "metadatas", "distances"]
        )
        
        # Format results
        relevant_docs = []
        for i in range(len(results["documents"][0])):
            relevant_docs.append({
                "content": results["documents"][0][i],
                "metadata": results["metadatas"][0][i],
                "similarity_score": 1 - results["distances"][0][i],  # Convert distance to similarity
                "id": results["ids"][0][i] if "ids" in results else None
            })
        
        logger.debug(f"Found {len(relevant_docs)} relevant documents for query: {query[:50]}...")
        return relevant_docs
    
    def populate_base_knowledge(self) -> None:
        """Populate the knowledge base with foundational vertiport information"""
        
        # FAA Vertiport Design Guidelines
        faa_guidelines = [
            {
                "content": "Vertiport landing pads should be at least 1.5 times the overall length of the largest aircraft to be accommodated, with a minimum diameter of 30 feet for small eVTOL aircraft.",
                "metadata": {
                    "source": "FAA Interim Guidance",
                    "category": "design_standards",
                    "topic": "landing_pads",
                    "authority": "FAA"
                }
            },
            {
                "content": "Charging stations for eVTOL aircraft should provide Level 3 DC fast charging capabilities with power outputs between 50kW to 350kW depending on aircraft battery capacity.",
                "metadata": {
                    "source": "eVTOL Infrastructure Standards",
                    "category": "charging_infrastructure", 
                    "topic": "power_requirements",
                    "authority": "Industry Standard"
                }
            },
            {
                "content": "Passenger security screening at vertiports follows TSA guidelines but may be streamlined for short-distance flights under 150 miles with reduced baggage requirements.",
                "metadata": {
                    "source": "TSA Vertiport Security Guidelines",
                    "category": "security_procedures",
                    "topic": "passenger_screening",
                    "authority": "TSA"
                }
            },
            {
                "content": "eVTOL aircraft battery management systems should maintain battery temperature between 20-45°C during charging and provide automatic cutoff at 100% charge to prevent overcharging.",
                "metadata": {
                    "source": "eVTOL Safety Standards",
                    "category": "battery_management",
                    "topic": "charging_safety",
                    "authority": "ASTM"
                }
            },
            {
                "content": "Vertiport terminal capacity should accommodate peak passenger loads with minimum 10 square feet per passenger in waiting areas and 50 passengers per security checkpoint per hour.",
                "metadata": {
                    "source": "Vertiport Planning Guidelines",
                    "category": "terminal_design",
                    "topic": "capacity_planning",
                    "authority": "Urban Air Mobility"
                }
            }
        ]
        
        # Operational procedures
        operational_procedures = [
            {
                "content": "Aircraft arrival sequence: Approach clearance → Landing pad assignment → Post-landing inspection → Battery level check → Charging or boarding decision → Passenger operations.",
                "metadata": {
                    "source": "Vertiport Operations Manual",
                    "category": "procedures",
                    "topic": "aircraft_flow",
                    "authority": "Operations"
                }
            },
            {
                "content": "Passenger flow sequence: Terminal arrival → Security screening → Waiting area → Boarding call → Aircraft boarding → Departure. Average processing time: 15-25 minutes.",
                "metadata": {
                    "source": "Vertiport Operations Manual", 
                    "category": "procedures",
                    "topic": "passenger_flow",
                    "authority": "Operations"
                }
            },
            {
                "content": "Emergency procedures: All aircraft operations halt immediately, passengers evacuate to designated areas, emergency services contact ATC and ground control.",
                "metadata": {
                    "source": "Emergency Response Plan",
                    "category": "emergency_procedures",
                    "topic": "safety_protocols",
                    "authority": "Safety"
                }
            }
        ]
        
        # Performance metrics
        performance_metrics = [
            {
                "content": "Key Performance Indicators: Aircraft turnaround time (target: <45 minutes), passenger wait time (target: <15 minutes), charging pad utilization (optimal: 70-85%), operational efficiency score (target: >90%).",
                "metadata": {
                    "source": "Performance Standards",
                    "category": "metrics",
                    "topic": "kpis",
                    "authority": "Operations"
                }
            },
            {
                "content": "Charging efficiency metrics: Average charging time 30-40 minutes for 80% charge, charging pad availability >95%, battery health monitoring with predictive maintenance alerts.",
                "metadata": {
                    "source": "Charging Operations Manual",
                    "category": "metrics",
                    "topic": "charging_performance",
                    "authority": "Maintenance"
                }
            }
        ]
        
        # Add all documents to knowledge base
        all_docs = faa_guidelines + operational_procedures + performance_metrics
        
        for doc in all_docs:
            self.add_document(
                content=doc["content"],
                metadata=doc["metadata"],
                doc_id=f"{doc['metadata']['category']}_{doc['metadata']['topic']}_{hash(doc['content']) % 10000}"
            )
        
        logger.info(f"Populated knowledge base with {len(all_docs)} foundational documents")
    
    def add_dynamic_data(self, simulation_status: Dict[str, Any]) -> None:
        """Add current simulation data to knowledge base for real-time context"""
        
        # Current operational status
        current_status = f"""
        Current Vertiport Status:
        - Active aircraft: {simulation_status.get('aircraft_count', 0)}
        - Passengers in terminal: {simulation_status.get('passenger_count', 0)}
        - Security queue length: {simulation_status.get('security_queue_length', 0)}
        - Charging utilization: {simulation_status.get('vertiport_status', {}).get('utilization_stats', {}).get('charging_pads', {}).get('utilization_rate', 0):.1f}%
        - Average passenger wait time: {simulation_status.get('metrics', {}).get('avg_passenger_wait_time_minutes', 0):.1f} minutes
        - Operational efficiency: {simulation_status.get('metrics', {}).get('operational_efficiency', 0):.1f}%
        """
        
        self.add_document(
            content=current_status,
            metadata={
                "source": "Live Simulation Data",
                "category": "real_time_status",
                "topic": "current_operations",
                "timestamp": datetime.now().isoformat(),
                "authority": "Simulation Engine"
            },
            doc_id=f"current_status_{datetime.now().timestamp()}"
        )
        
        logger.debug("Added current simulation status to knowledge base")
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """Get statistics about the knowledge base"""
        
        count = self.collection.count()
        
        # Get sample of metadata to analyze categories
        if count > 0:
            sample_results = self.collection.get(limit=min(100, count), include=["metadatas"])
            categories = {}
            topics = {}
            
            for metadata in sample_results["metadatas"]:
                category = metadata.get("category", "unknown")
                topic = metadata.get("topic", "unknown")
                
                categories[category] = categories.get(category, 0) + 1
                topics[topic] = topics.get(topic, 0) + 1
            
            return {
                "total_documents": count,
                "categories": categories,
                "topics": topics,
                "embedding_model": self.embedding_model_name
            }
        else:
            return {"total_documents": 0, "categories": {}, "topics": {}}


class VertiportRAGPipeline:
    """RAG pipeline for processing natural language queries with vertiport context"""
    
    def __init__(self, knowledge_base: VertiportKnowledgeBase):
        self.knowledge_base = knowledge_base
        
    def process_query(self, 
                     query: str, 
                     simulation_context: Optional[Dict[str, Any]] = None,
                     max_context_docs: int = 5) -> Dict[str, Any]:
        """Process a natural language query using RAG approach"""
        
        # Add current simulation data if provided
        if simulation_context:
            self.knowledge_base.add_dynamic_data(simulation_context)
        
        # Retrieve relevant documents
        relevant_docs = self.knowledge_base.search_relevant_docs(
            query=query,
            n_results=max_context_docs
        )
        
        # Build context for LLM
        context_sections = []
        for doc in relevant_docs:
            if doc["similarity_score"] > 0.3:  # Only include reasonably relevant docs
                context_sections.append({
                    "content": doc["content"],
                    "source": doc["metadata"].get("source", "Unknown"),
                    "category": doc["metadata"].get("category", "general"),
                    "relevance_score": doc["similarity_score"]
                })
        
        # Construct LLM prompt with retrieved context
        context_text = self._build_context_text(context_sections)
        
        # Analyze query intent
        query_intent = self._analyze_query_intent(query)
        
        return {
            "original_query": query,
            "query_intent": query_intent,
            "retrieved_context": context_sections,
            "context_text": context_text,
            "ready_for_llm": True,
            "metadata": {
                "num_context_docs": len(context_sections),
                "avg_relevance_score": np.mean([doc["relevance_score"] for doc in context_sections]) if context_sections else 0.0,
                "has_simulation_context": simulation_context is not None
            }
        }
    
    def _build_context_text(self, context_sections: List[Dict[str, Any]]) -> str:
        """Build formatted context text for LLM prompt"""
        
        if not context_sections:
            return "No relevant context found in knowledge base."
        
        context_text = "RELEVANT CONTEXT:\n\n"
        
        for i, section in enumerate(context_sections, 1):
            context_text += f"{i}. {section['content']}\n"
            context_text += f"   Source: {section['source']} ({section['category']})\n"
            context_text += f"   Relevance: {section['relevance_score']:.2f}\n\n"
        
        return context_text
    
    def _analyze_query_intent(self, query: str) -> Dict[str, Any]:
        """Analyze query to determine intent and required information"""
        
        query_lower = query.lower()
        
        # Intent classification
        intents = {
            "status_inquiry": ["status", "current", "now", "how many", "what is"],
            "simulation_command": ["simulate", "run", "test", "what if", "scenario"],
            "operational_guidance": ["how to", "procedure", "guidelines", "should", "recommended"],
            "performance_analysis": ["performance", "metrics", "efficiency", "utilization", "wait time"],
            "troubleshooting": ["problem", "issue", "error", "wrong", "not working", "help"]
        }
        
        detected_intents = []
        for intent, keywords in intents.items():
            if any(keyword in query_lower for keyword in keywords):
                detected_intents.append(intent)
        
        # Entity extraction (simplified)
        entities = {
            "aircraft": ["aircraft", "evtol", "plane", "flight"],
            "passenger": ["passenger", "people", "person", "customer"],
            "charging": ["charging", "battery", "power", "charge"],
            "security": ["security", "screening", "checkpoint"],
            "delay": ["delay", "wait", "slow", "late"],
            "utilization": ["utilization", "capacity", "full", "occupied"]
        }
        
        detected_entities = []
        for entity, keywords in entities.items():
            if any(keyword in query_lower for keyword in keywords):
                detected_entities.append(entity)
        
        return {
            "primary_intent": detected_intents[0] if detected_intents else "general_inquiry",
            "all_intents": detected_intents,
            "entities": detected_entities,
            "requires_simulation_data": any(intent in ["status_inquiry", "simulation_command", "performance_analysis"] 
                                          for intent in detected_intents),
            "query_complexity": "complex" if len(detected_intents) > 1 else "simple"
        }


# Convenience functions
def create_rag_system(persist_directory: str = "./data/chromadb") -> VertiportRAGPipeline:
    """Create and initialize the complete RAG system"""
    
    # Ensure directory exists
    os.makedirs(persist_directory, exist_ok=True)
    
    # Create knowledge base
    kb = VertiportKnowledgeBase(persist_directory=persist_directory)
    
    # Populate with base knowledge if empty
    if kb.collection.count() == 0:
        kb.populate_base_knowledge()
    
    # Create RAG pipeline
    rag_pipeline = VertiportRAGPipeline(kb)
    
    logger.info("RAG system initialized successfully")
    return rag_pipeline