"""
Google Gemini LLM client
"""

import os
from typing import Dict, Optional, Any
import google.generativeai as genai
from .base import BaseLLMClient, LLMResponse


class GeminiClient(BaseLLMClient):
    """Client for Google Gemini API"""
    
    def __init__(self, api_key: Optional[str] = None, model: str = "gemini-2.5-flash"):
        """
        Initialize Gemini client.
        
        Args:
            api_key: Gemini API key (or set GEMINI_API_KEY env var)
            model: Model name (default: gemini-pro)
        """
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        self.model_name = model
        self._client = None
        self._configured = False
        
        if self.api_key:
            try:
                genai.configure(api_key=self.api_key)
                # Remove 'models/' prefix if present
                if self.model_name:
                    model_name = self.model_name.replace('models/', '')
                else:
                    model_name = "gemini-2.5-flash"  # Default model
                self._client = genai.GenerativeModel(model_name)
                self._configured = True
            except Exception as e:
                print(f"Warning: Failed to configure Gemini client: {e}")
    
    def is_available(self) -> bool:
        """Check if Gemini client is available"""
        return self._configured and self._client is not None
    
    async def generate(self, prompt: str, **kwargs) -> str:
        """
        Generate response using Gemini.
        
        Args:
            prompt: Input prompt
            **kwargs: Additional parameters
                - temperature: float (default: 0.7)
                - max_output_tokens: int (default: 2048)
        
        Returns:
            Generated text response
        """
        if not self.is_available():
            raise RuntimeError("Gemini client is not properly configured")
        
        try:
            generation_config = {
                "temperature": kwargs.get("temperature", 0.7),
                "max_output_tokens": kwargs.get("max_output_tokens", 2048),
            }
            
            response = self._client.generate_content(
                prompt,
                generation_config=generation_config
            )
            
            return response.text
        
        except Exception as e:
            raise RuntimeError(f"Gemini API error: {str(e)}")
    
    def generate_sync(self, prompt: str, **kwargs) -> LLMResponse:
        """
        Synchronous version of generate (for compatibility).
        
        Args:
            prompt: Input prompt
            **kwargs: Additional parameters
        
        Returns:
            LLMResponse object
        """
        if not self.is_available():
            raise RuntimeError("Gemini client is not properly configured")
        
        try:
            generation_config = {
                "temperature": kwargs.get("temperature", 0.7),
                "max_output_tokens": kwargs.get("max_output_tokens", 2048),
            }
            
            response = self._client.generate_content(
                prompt,
                generation_config=generation_config
            )
            
            usage = {
                "prompt_tokens": len(prompt.split()) if hasattr(response, 'usage_metadata') else None,
            }
            
            return LLMResponse(
                content=response.text,
                model=self.model_name,
                usage=usage
            )
        
        except Exception as e:
            raise RuntimeError(f"Gemini API error: {str(e)}")
