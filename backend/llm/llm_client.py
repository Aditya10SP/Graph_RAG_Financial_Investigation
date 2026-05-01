"""LLM client with Groq primary and Ollama fallback."""
import logging
from typing import Optional, Dict, Any, List
from groq import Groq
import ollama
from backend.config import settings

logger = logging.getLogger(__name__)


class LLMClient:
    """LLM client with automatic fallback from Groq to Ollama."""
    
    def __init__(self):
        """Initialize LLM clients."""
        self.groq_client = None
        self.use_groq = False
        
        # Initialize Groq if API key available
        if settings.groq_api_key:
            try:
                self.groq_client = Groq(api_key=settings.groq_api_key)
                self.use_groq = True
                logger.info("Groq API initialized successfully")
            except Exception as e:
                logger.warning(f"Failed to initialize Groq API: {e}. Will use Ollama fallback.")
        else:
            logger.info("No Groq API key found. Using Ollama as primary.")
    
    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        model_type: str = "reasoning",  # "reasoning" or "fast"
        temperature: float = 0.7,
        max_tokens: int = 2000
    ) -> str:
        """
        Generate text using LLM with automatic fallback.
        
        Args:
            prompt: User prompt
            system_prompt: System prompt (optional)
            model_type: "reasoning" for complex tasks, "fast" for simple tasks
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            
        Returns:
            Generated text
        """
        # Try Groq first if available
        if self.use_groq and self.groq_client:
            try:
                return self._generate_groq(prompt, system_prompt, temperature, max_tokens)
            except Exception as e:
                logger.warning(f"Groq API failed: {e}. Falling back to Ollama.")
        
        # Fallback to Ollama
        return self._generate_ollama(prompt, system_prompt, model_type, temperature, max_tokens)
    
    def _generate_groq(
        self,
        prompt: str,
        system_prompt: Optional[str],
        temperature: float,
        max_tokens: int
    ) -> str:
        """Generate using Groq API."""
        messages = []
        
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        
        messages.append({"role": "user", "content": prompt})
        
        response = self.groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens
        )
        
        return response.choices[0].message.content
    
    def _generate_ollama(
        self,
        prompt: str,
        system_prompt: Optional[str],
        model_type: str,
        temperature: float,
        max_tokens: int
    ) -> str:
        """Generate using Ollama."""
        # Select model based on task type
        model = (
            settings.ollama_model_reasoning 
            if model_type == "reasoning" 
            else settings.ollama_model_fast
        )
        
        messages = []
        
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        
        messages.append({"role": "user", "content": prompt})
        
        response = ollama.chat(
            model=model,
            messages=messages,
            options={
                "temperature": temperature,
                "num_predict": max_tokens
            }
        )
        
        return response['message']['content']
    
    def generate_json(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        model_type: str = "fast"
    ) -> Dict[str, Any]:
        """
        Generate JSON response.
        
        Args:
            prompt: User prompt
            system_prompt: System prompt
            model_type: Model type to use
            
        Returns:
            Parsed JSON response
        """
        import json
        
        full_prompt = prompt + "\n\nRespond with valid JSON only."
        response = self.generate(full_prompt, system_prompt, model_type, temperature=0.3)
        
        # Extract JSON from response (handle markdown code blocks)
        response = response.strip()
        if response.startswith("```json"):
            response = response[7:]
        if response.startswith("```"):
            response = response[3:]
        if response.endswith("```"):
            response = response[:-3]
        
        return json.loads(response.strip())


# Global LLM client instance
llm_client = LLMClient()
