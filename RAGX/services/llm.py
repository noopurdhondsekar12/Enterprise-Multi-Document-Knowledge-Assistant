"""
LLM service for interfacing with Ollama.
"""

from typing import List, Dict, Optional, Iterator
import requests
import json

from configs.settings import settings
from configs.prompts import RAG_SYSTEM_PROMPT, RAG_QUERY_PROMPT
from utils.logger import llm_logger


class OllamaLLM:
    """Interface to Ollama LLM service."""
    
    def __init__(
        self,
        base_url: str = settings.ollama_base_url,
        model: str = settings.ollama_model,
        temperature: float = 0.7
    ):
        """
        Initialize Ollama LLM.
        
        Args:
            base_url: Ollama API base URL
            model: Model name
            temperature: Sampling temperature
        """
        self.base_url = base_url
        self.model = model
        self.temperature = temperature
        self.logger = llm_logger
        
        # Verify connection
        self._verify_connection()
    
    def _verify_connection(self) -> bool:
        """Verify connection to Ollama."""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            if response.status_code == 200:
                self.logger.info(f"Connected to Ollama at {self.base_url}")
                return True
            else:
                self.logger.error(f"Failed to connect to Ollama: {response.status_code}")
                return False
        except Exception as e:
            self.logger.error(f"Ollama connection error: {str(e)}")
            return False
    
    def generate(
        self,
        prompt: str,
        context: Optional[str] = None,
        chat_history: Optional[List[Dict]] = None
    ) -> str:
        """
        Generate response from LLM.
        
        Args:
            prompt: User prompt
            context: Retrieved context
            chat_history: Chat history for context
            
        Returns:
            Generated response
        """
        try:
            # Build full prompt
            full_prompt = self._build_prompt(prompt, context, chat_history)
            
            # Call Ollama
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": full_prompt,
                    "temperature": self.temperature,
                    "stream": False
                },
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                generated_text = result.get('response', '')
                
                self.logger.info(f"Generated response ({len(generated_text)} chars)")
                return generated_text
            else:
                self.logger.error(f"LLM error: {response.status_code}")
                return "Error generating response"
                
        except Exception as e:
            self.logger.error(f"Error in LLM generation: {str(e)}")
            return "Error generating response"
    
    def stream_generate(
        self,
        prompt: str,
        context: Optional[str] = None,
        chat_history: Optional[List[Dict]] = None
    ) -> Iterator[str]:
        """
        Stream generated response from LLM.
        
        Args:
            prompt: User prompt
            context: Retrieved context
            chat_history: Chat history
            
        Yields:
            Response tokens as they're generated
        """
        try:
            # Build full prompt
            full_prompt = self._build_prompt(prompt, context, chat_history)
            
            # Call Ollama with streaming
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": full_prompt,
                    "temperature": self.temperature,
                    "stream": True
                },
                stream=True,
                timeout=120
            )
            
            if response.status_code == 200:
                for line in response.iter_lines():
                    if line:
                        data = json.loads(line)
                        token = data.get('response', '')
                        if token:
                            yield token
                
                self.logger.info("Streaming generation completed")
            else:
                self.logger.error(f"Streaming error: {response.status_code}")
                yield "Error generating response"
                
        except Exception as e:
            self.logger.error(f"Error in streaming generation: {str(e)}")
            yield "Error generating response"
    
    def _build_prompt(
        self,
        query: str,
        context: Optional[str] = None,
        chat_history: Optional[List[Dict]] = None
    ) -> str:
        """
        Build complete prompt for LLM.
        
        Args:
            query: User query
            context: Retrieved documents
            chat_history: Previous messages
            
        Returns:
            Complete prompt
        """
        # Format chat history
        history_text = ""
        if chat_history:
            for msg in chat_history[-5:]:  # Last 5 messages
                role = msg.get('role', 'unknown')
                content = msg.get('content', '')
                history_text += f"{role}: {content}\n"
        
        # Build prompt using template
        prompt = RAG_QUERY_PROMPT.format(
            context=context or "No context provided",
            chat_history=history_text or "No chat history",
            question=query
        )
        
        return prompt
    
    def get_available_models(self) -> List[str]:
        """Get list of available models in Ollama."""
        try:
            response = requests.get(f"{self.base_url}/api/tags")
            if response.status_code == 200:
                models = response.json().get('models', [])
                return [m['name'] for m in models]
            return []
        except Exception as e:
            self.logger.error(f"Error fetching models: {str(e)}")
            return []
    
    def check_model_loaded(self) -> bool:
        """Check if configured model is loaded."""
        try:
            models = self.get_available_models()
            return self.model in models
        except Exception as e:
            self.logger.warning(f"Error checking model: {str(e)}")
            return False
