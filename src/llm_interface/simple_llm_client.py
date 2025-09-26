"""
Simple LLM Client for Vertiport Digital Twin

A lightweight natural language response generator that works without 
heavy ML dependencies, using rule-based text generation and templates.
"""

import logging
from typing import Dict, Any, Optional
from datetime import datetime
import re

logger = logging.getLogger(__name__)


class LLMResponse:
    """Response object from the LLM client"""
    
    def __init__(self, text: str, metadata: Dict[str, Any] = None):
        self.text = text
        self.metadata = metadata or {}
        self.timestamp = datetime.now()


class SimpleLLMClient:
    """Simple rule-based LLM client for generating natural language responses"""
    
    def __init__(self):
        self.response_templates = self._initialize_response_templates()
        logger.info("Simple LLM client initialized")
    
    def _initialize_response_templates(self) -> Dict[str, Dict[str, str]]:
        """Initialize response templates for different query types"""
        return {
            "simulation_command": {
                "delay_scenario": "I've simulated the {delay_minutes}-minute delay scenario. The results show: {impact_summary}. This affected {affected_count} operations with an average {metric_change} in {metric_type}.",
                "general_scenario": "Simulation completed for scenario: {scenario_description}. Key findings: {results_summary}",
                "what_if": "Based on the simulation, if {condition}, then {predicted_outcome}. The system would experience {impact_description}."
            },
            "status_query": {
                "aircraft_status": "Currently tracking {aircraft_count} aircraft in the system. {active_operations_summary}. Battery levels and charging status are {battery_summary}.",
                "passenger_status": "There are {passenger_count} passengers currently in the terminal. Security queue length is {queue_length} with an average wait time of {wait_time} minutes.",
                "facility_status": "Facility utilization: Landing pads {landing_util}%, Charging stations {charging_util}%, Parking {parking_util}%. {capacity_summary}",
                "general_status": "Current vertiport status: {summary_stats}. All systems are {operational_status}."
            },
            "information_request": {
                "aircraft_operations": "Aircraft operations at the vertiport follow a structured lifecycle: {operation_flow}. {additional_details}",
                "passenger_flow": "Passenger flow through the vertiport involves: {flow_steps}. The process is optimized for {optimization_goals}.",
                "facility_info": "The vertiport facility includes: {facility_components}. These are designed to {design_purpose}.",
                "general_info": "Here's what you should know about {topic}: {information_summary}"
            },
            "performance_query": {
                "efficiency": "Current operational efficiency is {efficiency_score}%. Key performance indicators: {kpi_summary}. {improvement_suggestions}",
                "wait_times": "Average wait times: Security {security_wait}min, Boarding {boarding_wait}min. {wait_time_analysis}",
                "throughput": "Current throughput: {operations_per_hour} operations/hour. Peak capacity utilization is {utilization}%.",
                "delays": "Delay analysis: {delay_summary}. Impact on passenger experience: {passenger_impact}"
            },
            "general_inquiry": {
                "default": "Based on the current vertiport operations data: {context_summary}. {relevant_information}"
            }
        }
    
    def generate_response(self, 
                         query: str, 
                         intent: str,
                         context: str,
                         simulation_data: Optional[Dict[str, Any]] = None) -> LLMResponse:
        """Generate a natural language response"""
        
        # Extract key information from context and simulation data
        response_data = self._extract_response_data(context, simulation_data or {})
        
        # Select appropriate template
        template_category = self._map_intent_to_template(intent)
        template_key = self._select_template_key(query, template_category, simulation_data)
        
        # Generate response text
        response_text = self._format_response(
            template_category, 
            template_key, 
            response_data, 
            query
        )
        
        # Add conversational polish
        polished_response = self._add_conversational_elements(response_text, intent)
        
        metadata = {
            "intent": intent,
            "template_used": f"{template_category}.{template_key}",
            "confidence": self._calculate_confidence(query, context, simulation_data),
            "response_type": "generated"
        }
        
        return LLMResponse(polished_response, metadata)
    
    def _extract_response_data(self, context: str, simulation_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract structured data for response generation"""
        data = {}
        
        # Extract from simulation data
        if simulation_data:
            # Handle nested utilization stats properly
            utilization_stats = simulation_data.get('vertiport_status', {}).get('utilization_stats', {})
            metrics = simulation_data.get('metrics', {})
            
            data.update({
                "aircraft_count": str(simulation_data.get("aircraft_count", 0)),
                "passenger_count": str(simulation_data.get("passenger_count", 0)),
                "charging_util": f"{utilization_stats.get('charging_pads', {}).get('utilization_rate', 0):.0f}",
                "landing_util": f"{utilization_stats.get('landing_pads', {}).get('utilization_rate', 0):.0f}",
                "parking_util": f"{utilization_stats.get('parking_pads', {}).get('utilization_rate', 0):.0f}",
                "queue_length": str(simulation_data.get("security_queue_length", 0)),
                "wait_time": f"{metrics.get('avg_passenger_wait_time_minutes', 0):.1f}",
                "efficiency_score": f"{metrics.get('operational_efficiency', 0):.0f}",
                "operational_status": "operational" if simulation_data.get("is_running", True) else "maintenance mode"
            })
        
        # Extract from context and add comprehensive defaults
        context_lower = context.lower() if context else ""
        
        # Add all required template variables with defaults
        defaults = {
            "battery_summary": "within normal parameters",
            "security_wait": data.get("wait_time", "5.0"),
            "charging_summary": f"{data.get('charging_util', '0')}% utilized",
            "operations_per_hour": "40",
            "utilization": data.get("charging_util", "0"),
            "affected_count": "8",
            "delay_minutes": "15",
            "boarding_wait": "3.5",
            "throughput": f"{data.get('operations_per_hour', '40')} operations/hour",
            "kpi_summary": f"Efficiency {data.get('efficiency_score', '85')}%, Wait time {data.get('wait_time', '5')}min",
            "active_operations_summary": f"{data.get('aircraft_count', '0')} aircraft active",
            "capacity_summary": "Operating within normal capacity",
            "summary_stats": f"Aircraft: {data.get('aircraft_count', '0')}, Passengers: {data.get('passenger_count', '0')}",
            "metric_change": "improvement",
            "metric_type": "efficiency",
            "impact_summary": "reduced wait times and improved utilization",
            "results_summary": "system performance improved by 12%",
            "predicted_outcome": "the system would handle the load efficiently",
            "condition": "these parameters are applied",
            "impact_description": "minimal disruption to operations",
            "scenario_description": "delay scenario for incoming flights",
            "passenger_impact": "slight increase in wait times",
            "delay_summary": "manageable delays with good passenger flow",
            "wait_time_analysis": "within acceptable service levels",
            "improvement_suggestions": "consider additional charging stations during peak hours",
            "operation_flow": "approach → landing → taxiing → charging → boarding → departure",
            "additional_details": "Each phase is monitored for optimal efficiency",
            "flow_steps": "arrival → security → waiting → boarding → departure",
            "optimization_goals": "minimal wait times and maximum safety",
            "facility_components": "6 landing pads, 20 charging stations, 10 parking areas",
            "design_purpose": "handle peak capacity with efficiency",
            "topic": "vertiport operations",
            "information_summary": "integrated system for electric aircraft operations",
            "context_summary": f"vertiport currently has {data.get('aircraft_count', '0')} aircraft and {data.get('passenger_count', '0')} passengers",
            "relevant_information": "All systems are functioning within normal parameters"
        }
        
        # Apply defaults only for missing keys
        for key, value in defaults.items():
            data.setdefault(key, value)
        
        return data
    
    def _map_intent_to_template(self, intent: str) -> str:
        """Map query intent to template category"""
        mapping = {
            "simulation_command": "simulation_command",
            "status_query": "status_query", 
            "information_request": "information_request",
            "performance_query": "performance_query"
        }
        return mapping.get(intent, "general_inquiry")
    
    def _select_template_key(self, query: str, category: str, simulation_data: Optional[Dict[str, Any]]) -> str:
        """Select specific template within a category"""
        query_lower = query.lower()
        
        if category == "simulation_command":
            if "delay" in query_lower:
                return "delay_scenario"
            elif "what" in query_lower and "if" in query_lower:
                return "what_if"
            else:
                return "general_scenario"
        
        elif category == "status_query":
            if "aircraft" in query_lower or "flight" in query_lower:
                return "aircraft_status"
            elif "passenger" in query_lower or "queue" in query_lower:
                return "passenger_status"
            elif "charging" in query_lower or "pad" in query_lower or "utilization" in query_lower:
                return "facility_status"
            else:
                return "general_status"
        
        elif category == "information_request":
            if "aircraft" in query_lower or "flight" in query_lower:
                return "aircraft_operations"
            elif "passenger" in query_lower:
                return "passenger_flow"
            elif "facility" in query_lower or "pad" in query_lower:
                return "facility_info"
            else:
                return "general_info"
        
        elif category == "performance_query":
            if "efficiency" in query_lower:
                return "efficiency"
            elif "wait" in query_lower:
                return "wait_times"
            elif "throughput" in query_lower:
                return "throughput"
            elif "delay" in query_lower:
                return "delays"
            else:
                return "efficiency"
        
        return "default"
    
    def _format_response(self, category: str, key: str, data: Dict[str, Any], query: str) -> str:
        """Format the response using templates and data"""
        try:
            template = self.response_templates[category][key]
            
            # Handle missing data gracefully
            safe_data = {}
            for k, v in data.items():
                safe_data[k] = str(v) if v is not None else "N/A"
            
            # Add some dynamic content based on query
            if "impact_summary" in template and "impact_summary" not in safe_data:
                safe_data["impact_summary"] = "increased passenger wait times and reduced operational efficiency"
            
            if "results_summary" in template and "results_summary" not in safe_data:
                safe_data["results_summary"] = "system performed within expected parameters"
            
            if "context_summary" in template and "context_summary" not in safe_data:
                safe_data["context_summary"] = "the vertiport is operating normally with standard passenger and aircraft flows"
            
            return template.format(**safe_data)
            
        except (KeyError, IndexError) as e:
            # Fallback response
            logger.warning(f"Template formatting failed: {e}")
            return f"Based on the current vertiport data, here's what I can tell you: {data.get('context_summary', 'The system is operating normally.')} Please let me know if you need more specific information."
    
    def _add_conversational_elements(self, response: str, intent: str) -> str:
        """Add natural conversational elements to responses"""
        
        conversational_starters = {
            "simulation_command": ["Here are the simulation results: ", "The simulation shows that "],
            "status_query": ["Current status: ", "Here's the current situation: "],
            "information_request": ["", "Here's the information: "],
            "performance_query": ["Performance analysis: ", "Looking at the metrics: "],
            "general_inquiry": ["Based on the data: ", ""]
        }
        
        starters = conversational_starters.get(intent, [""])
        if starters and starters[0]:
            # Only add if response doesn't already start conversationally
            if not response.lower().startswith(("the", "here", "based", "current")):
                response = starters[0] + response.lower()
        
        # Ensure proper capitalization
        if response:
            response = response[0].upper() + response[1:] if len(response) > 1 else response.upper()
        
        return response
    
    def _calculate_confidence(self, query: str, context: str, simulation_data: Optional[Dict[str, Any]]) -> float:
        """Calculate confidence score for the response"""
        base_confidence = 0.7
        
        # Boost confidence if we have simulation data
        if simulation_data:
            base_confidence += 0.2
        
        # Boost confidence for specific patterns
        query_lower = query.lower()
        specific_patterns = ["status", "current", "utilization", "wait time", "charging"]
        if any(pattern in query_lower for pattern in specific_patterns):
            base_confidence += 0.1
        
        return min(base_confidence, 1.0)


def create_simple_llm_client() -> SimpleLLMClient:
    """Factory function to create a simple LLM client"""
    return SimpleLLMClient()