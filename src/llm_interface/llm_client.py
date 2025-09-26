"""
LLM Client for Vertiport Digital Twin

Handles communication with Language Models for natural language processing
of vertiport operations queries. Supports both local and cloud-based LLMs.
"""

import logging
import json
import os
from typing import Dict, List, Any, Optional
from datetime import datetime
import openai
from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
import torch

logger = logging.getLogger(__name__)


class LLMResponse:
    """Structured response from LLM"""
    
    def __init__(self, 
                 response_text: str,
                 confidence_score: float = 0.0,
                 sources: Optional[List[str]] = None,
                 metadata: Optional[Dict[str, Any]] = None):
        
        self.response_text = response_text
        self.confidence_score = confidence_score
        self.sources = sources or []
        self.metadata = metadata or {}
        self.timestamp = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "response": self.response_text,
            "confidence": self.confidence_score,
            "sources": self.sources,
            "metadata": self.metadata,
            "timestamp": self.timestamp.isoformat()
        }


class VertiportLLMClient:
    """LLM client for processing vertiport queries"""
    
    def __init__(self, 
                 model_type: str = "local",
                 model_name: str = "microsoft/DialoGPT-medium",
                 api_key: Optional[str] = None):
        
        self.model_type = model_type
        self.model_name = model_name
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        
        self.model = None
        self.tokenizer = None
        self.pipeline = None
        
        self._initialize_model()
    
    def _initialize_model(self) -> None:
        """Initialize the LLM based on model type"""
        
        try:
            if self.model_type == "openai" and self.api_key:
                openai.api_key = self.api_key
                logger.info("Initialized OpenAI client")
                
            elif self.model_type == "local":
                # Use a smaller model suitable for the environment
                self.tokenizer = AutoTokenizer.from_pretrained("distilgpt2")
                self.model = AutoModelForCausalLM.from_pretrained("distilgpt2")
                
                # Add padding token if it doesn't exist
                if self.tokenizer.pad_token is None:
                    self.tokenizer.pad_token = self.tokenizer.eos_token
                
                # Create text generation pipeline
                self.pipeline = pipeline(
                    "text-generation",
                    model=self.model,
                    tokenizer=self.tokenizer,
                    max_length=200,
                    do_sample=True,
                    temperature=0.7,
                    pad_token_id=self.tokenizer.eos_token_id
                )
                
                logger.info(f"Initialized local model: {self.model_name}")
                
            else:
                # Fallback to rule-based responses
                logger.warning("No valid LLM configured, falling back to rule-based responses")
                
        except Exception as e:
            logger.error(f"Failed to initialize LLM: {e}")
            logger.warning("Falling back to rule-based responses")
    
    def generate_response(self, 
                         prompt: str,
                         context: Optional[str] = None,
                         max_tokens: int = 150) -> LLMResponse:
        """Generate response using the configured LLM"""
        
        try:
            if self.model_type == "openai" and self.api_key:
                return self._generate_openai_response(prompt, context, max_tokens)
                
            elif self.model_type == "local" and self.pipeline:
                return self._generate_local_response(prompt, context, max_tokens)
                
            else:
                return self._generate_fallback_response(prompt, context)
                
        except Exception as e:
            logger.error(f"Error generating LLM response: {e}")
            return self._generate_fallback_response(prompt, context)
    
    def _generate_openai_response(self, 
                                 prompt: str, 
                                 context: Optional[str],
                                 max_tokens: int) -> LLMResponse:
        """Generate response using OpenAI API"""
        
        system_message = """You are an expert assistant for vertiport operations and eVTOL aircraft management. 
        Provide accurate, helpful responses about vertiport operations, aircraft procedures, passenger flow, 
        and operational metrics. Base your responses on the provided context when available."""
        
        messages = [{"role": "system", "content": system_message}]
        
        if context:
            messages.append({"role": "user", "content": f"Context: {context}"})
        
        messages.append({"role": "user", "content": prompt})
        
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=messages,
            max_tokens=max_tokens,
            temperature=0.7
        )
        
        response_text = response.choices[0].message.content
        
        return LLMResponse(
            response_text=response_text,
            confidence_score=0.8,  # OpenAI generally reliable
            sources=["OpenAI GPT-3.5"],
            metadata={"model": "gpt-3.5-turbo", "tokens_used": response.usage.total_tokens}
        )
    
    def _generate_local_response(self, 
                                prompt: str, 
                                context: Optional[str],
                                max_tokens: int) -> LLMResponse:
        """Generate response using local model"""
        
        # Construct prompt with context
        full_prompt = "Vertiport Operations Assistant:\n\n"
        
        if context:
            full_prompt += f"Context: {context}\n\n"
        
        full_prompt += f"Question: {prompt}\n\nResponse:"
        
        # Generate response
        generated = self.pipeline(
            full_prompt,
            max_length=len(full_prompt.split()) + max_tokens,
            num_return_sequences=1,
            truncation=True
        )
        
        # Extract generated text (remove prompt)
        full_response = generated[0]["generated_text"]
        response_text = full_response[len(full_prompt):].strip()
        
        # Clean up response
        if not response_text:
            response_text = "I understand your query about vertiport operations. Could you provide more specific details?"
        
        return LLMResponse(
            response_text=response_text,
            confidence_score=0.6,  # Local models less reliable
            sources=["Local LLM"],
            metadata={"model": self.model_name, "method": "local_generation"}
        )
    
    def _generate_fallback_response(self, 
                                   prompt: str, 
                                   context: Optional[str]) -> LLMResponse:
        """Generate rule-based fallback response"""
        
        prompt_lower = prompt.lower()
        
        # Pattern matching for common queries
        if "status" in prompt_lower or "current" in prompt_lower:
            response = "Based on current operations, I can provide status information about aircraft, passengers, and facility utilization. The simulation is actively monitoring vertiport operations."
            
        elif "charging" in prompt_lower:
            response = "Charging operations follow eVTOL battery management protocols. Typical charging time is 30-40 minutes for 80% charge capacity using Level 3 DC fast charging."
            
        elif "passenger" in prompt_lower and ("wait" in prompt_lower or "time" in prompt_lower):
            response = "Passenger wait times depend on security processing and aircraft availability. Target wait time is under 15 minutes from arrival to boarding."
            
        elif "simulate" in prompt_lower or "scenario" in prompt_lower:
            response = "I can help run simulation scenarios. Please specify the scenario parameters such as delays, passenger loads, or operational changes you'd like to test."
            
        elif "utilization" in prompt_lower:
            response = "Facility utilization metrics include landing pad availability, charging station usage, and terminal capacity. Optimal charging utilization is 70-85%."
            
        else:
            response = "I can help with vertiport operations including aircraft management, passenger flow, charging operations, and performance metrics. Could you be more specific about what you'd like to know?"
        
        return LLMResponse(
            response_text=response,
            confidence_score=0.5,
            sources=["Rule-based system"],
            metadata={"method": "pattern_matching", "fallback": True}
        )
    
    def format_simulation_response(self, 
                                  query: str,
                                  simulation_result: Dict[str, Any],
                                  context: Optional[str] = None) -> LLMResponse:
        """Format simulation results into natural language response"""
        
        # Extract key information from simulation result
        result_summary = []
        
        if "impact" in simulation_result:
            impact = simulation_result["impact"]
            
            if "delayed_aircraft" in impact:
                result_summary.append(f"Delayed {impact['delayed_aircraft']} aircraft by {impact.get('delay_minutes', 'unknown')} minutes")
            
            if "estimated_passenger_wait_increase" in impact:
                result_summary.append(f"Estimated passenger wait time increase: {impact['estimated_passenger_wait_increase']} minutes")
            
            if "utilization_rate" in impact:
                result_summary.append(f"Terminal utilization: {impact['utilization_rate']}")
        
        # Create formatted response
        if result_summary:
            response_text = f"Simulation results for your scenario:\n\n"
            response_text += "\n".join(f"• {item}" for item in result_summary)
        else:
            response_text = f"Simulation completed successfully. {json.dumps(simulation_result, indent=2)}"
        
        return LLMResponse(
            response_text=response_text,
            confidence_score=0.9,  # High confidence for simulation data
            sources=["Vertiport Simulation Engine"],
            metadata={"method": "simulation_formatting", "raw_result": simulation_result}
        )


# Convenience function
def create_llm_client(model_type: str = "local") -> VertiportLLMClient:
    """Create LLM client with fallback configuration"""
    
    # Try to use OpenAI if API key is available
    if model_type == "openai" and os.getenv("OPENAI_API_KEY"):
        return VertiportLLMClient(model_type="openai")
    else:
        # Default to local model
        return VertiportLLMClient(model_type="local")