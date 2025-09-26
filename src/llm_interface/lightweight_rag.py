"""
Lightweight RAG System for Vertiport Digital Twin

A disk-space efficient implementation that provides natural language query 
processing without heavy ML dependencies like ChromaDB or sentence-transformers.
"""

import logging
import json
import re
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
import os

logger = logging.getLogger(__name__)


class LightweightVertiportKnowledge:
    """Simple knowledge base using keyword matching and rule-based processing"""
    
    def __init__(self):
        self.knowledge_base = self._initialize_knowledge_base()
        self.intent_patterns = self._initialize_intent_patterns()
        logger.info("Lightweight RAG system initialized")
    
    def _initialize_knowledge_base(self) -> Dict[str, Any]:
        """Initialize the vertiport knowledge base with operational data"""
        return {
            "aircraft_operations": {
                "keywords": ["aircraft", "plane", "evtol", "flight", "landing", "takeoff", "departure", "arrival"],
                "states": ["approaching", "landing", "landed", "taxiing", "charging", "boarding", "departing"],
                "information": {
                    "battery_requirements": "Aircraft with battery below 30% require charging before next flight",
                    "charging_time": "Standard charging takes 30-35 minutes",
                    "turnaround_time": "Average aircraft turnaround is 45-60 minutes",
                    "capacity": "Each aircraft can carry up to 4 passengers"
                }
            },
            "passenger_flow": {
                "keywords": ["passenger", "people", "traveler", "security", "queue", "wait", "boarding"],
                "states": ["arrived", "security_check", "waiting", "boarding", "boarded", "departed"],
                "information": {
                    "security_process": "Security screening takes 3-5 minutes per passenger",
                    "wait_times": "Target passenger wait time is under 10 minutes",
                    "queue_management": "Security queues are processed FIFO with priority passengers",
                    "terminal_capacity": "Terminal can accommodate up to 200 passengers"
                }
            },
            "facility_status": {
                "keywords": ["pad", "charging", "landing", "parking", "station", "utilization", "capacity"],
                "information": {
                    "landing_pads": "6 landing pads available for aircraft arrivals/departures",
                    "charging_stations": "20 charging stations with 150kW power each",
                    "parking_pads": "10 parking pads for aircraft storage",
                    "utilization_target": "Optimal charging utilization is 70-85%"
                }
            },
            "operational_metrics": {
                "keywords": ["efficiency", "performance", "metrics", "kpi", "delay", "throughput"],
                "information": {
                    "efficiency_factors": "Measured by wait times, utilization rates, and turnaround times",
                    "delay_impact": "15-minute delays typically increase passenger wait by 8-12 minutes",
                    "throughput": "Peak capacity is 40-50 aircraft operations per hour"
                }
            }
        }
    
    def _initialize_intent_patterns(self) -> Dict[str, List[str]]:
        """Initialize patterns for intent recognition"""
        return {
            "simulation_command": [
                r"simulate.*delay",
                r"run.*scenario",
                r"test.*condition",
                r"what.*if",
                r"model.*situation"
            ],
            "status_query": [
                r"what.*current",
                r"show.*status",
                r"current.*state",
                r"how.*many",
                r"what.*utilization"
            ],
            "information_request": [
                r"how.*work",
                r"explain.*",
                r"what.*mean",
                r"describe.*",
                r"tell.*about"
            ],
            "performance_query": [
                r"efficiency",
                r"performance",
                r"wait.*time",
                r"delay",
                r"throughput"
            ]
        }
    
    def classify_intent(self, query: str) -> str:
        """Classify the intent of a query using pattern matching"""
        query_lower = query.lower()
        
        for intent, patterns in self.intent_patterns.items():
            for pattern in patterns:
                if re.search(pattern, query_lower):
                    return intent
        
        return "general_inquiry"
    
    def find_relevant_context(self, query: str) -> Dict[str, Any]:
        """Find relevant context for a query using keyword matching"""
        query_lower = query.lower()
        relevant_sections = []
        confidence_scores = {}
        
        for section_name, section_data in self.knowledge_base.items():
            keywords = section_data.get("keywords", [])
            match_score = sum(1 for keyword in keywords if keyword in query_lower)
            
            if match_score > 0:
                relevant_sections.append(section_name)
                confidence_scores[section_name] = match_score / len(keywords)
        
        # Sort by relevance
        relevant_sections.sort(key=lambda x: confidence_scores[x], reverse=True)
        
        return {
            "relevant_sections": relevant_sections[:3],  # Top 3 most relevant
            "confidence_scores": confidence_scores,
            "context_data": {section: self.knowledge_base[section]["information"] 
                           for section in relevant_sections[:3]}
        }
    
    def generate_context_text(self, relevant_context: Dict[str, Any]) -> str:
        """Generate context text from relevant knowledge"""
        context_parts = []
        
        for section, info in relevant_context.get("context_data", {}).items():
            context_parts.append(f"{section.replace('_', ' ').title()}:")
            for key, value in info.items():
                context_parts.append(f"- {key.replace('_', ' ').title()}: {value}")
            context_parts.append("")
        
        return "\n".join(context_parts)


class LightweightRAGProcessor:
    """Lightweight RAG processor for natural language queries"""
    
    def __init__(self):
        self.knowledge_base = LightweightVertiportKnowledge()
    
    def process_query(self, query: str, simulation_context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Process a query through the lightweight RAG pipeline"""
        
        # Step 1: Intent classification
        intent = self.knowledge_base.classify_intent(query)
        
        # Step 2: Find relevant context
        relevant_context = self.knowledge_base.find_relevant_context(query)
        
        # Step 3: Generate context text
        context_text = self.knowledge_base.generate_context_text(relevant_context)
        
        # Step 4: Add simulation context if available
        if simulation_context:
            context_text += f"\n\nCurrent Simulation State:\n"
            for key, value in simulation_context.items():
                context_text += f"- {key}: {value}\n"
        
        return {
            "query": query,
            "intent": intent,
            "context_text": context_text,
            "relevant_sections": relevant_context["relevant_sections"],
            "confidence_scores": relevant_context["confidence_scores"],
            "processed_at": datetime.now().isoformat()
        }
    
    def extract_simulation_parameters(self, query: str) -> Dict[str, Any]:
        """Extract simulation parameters from natural language"""
        parameters = {}
        query_lower = query.lower()
        
        # Extract delay duration
        delay_match = re.search(r"(\d+)\s*(?:minute|min)", query_lower)
        if delay_match:
            parameters["delay_minutes"] = int(delay_match.group(1))
        
        # Extract time range
        time_matches = re.findall(r"(\d{1,2}):(\d{2})\s*(?:am|pm)?", query_lower)
        if len(time_matches) >= 2:
            parameters["start_time"] = f"{time_matches[0][0]}:{time_matches[0][1]}"
            parameters["end_time"] = f"{time_matches[1][0]}:{time_matches[1][1]}"
        
        # Extract entity types
        if "flight" in query_lower or "aircraft" in query_lower:
            parameters["entity_type"] = "aircraft"
        elif "passenger" in query_lower:
            parameters["entity_type"] = "passenger"
        
        # Extract numbers/quantities
        number_match = re.search(r"(\d+)", query_lower)
        if number_match and "delay_minutes" not in parameters:
            parameters["quantity"] = int(number_match.group(1))
        
        return parameters


def create_lightweight_rag_system() -> LightweightRAGProcessor:
    """Factory function to create a lightweight RAG system"""
    return LightweightRAGProcessor()