"""
Base LLM client interface
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any
from src.processors import CodeStructure


class BaseLLMClient(ABC):
    """Base class for LLM clients"""
    
    @abstractmethod
    async def generate(self, prompt: str, **kwargs) -> str:
        """
        Generate a response from the LLM.
        
        Args:
            prompt: The input prompt
            **kwargs: Additional parameters (temperature, max_tokens, etc.)
        
        Returns:
            Generated text response
        """
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """
        Check if the LLM client is properly configured and available.
        
        Returns:
            True if client is available, False otherwise
        """
        pass


class LLMResponse:
    """Wrapper for LLM responses"""
    
    def __init__(self, content: str, model: str, usage: Optional[Dict[str, Any]] = None):
        self.content = content
        self.model = model
        self.usage = usage or {}
    
    def __str__(self) -> str:
        return self.content
