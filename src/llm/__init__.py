"""
LLM Integration Layer
Handles communication with various LLM providers
"""

from .base import BaseLLMClient, LLMResponse
from .gemini_client import GeminiClient
from .huggingface_client import HuggingFaceClient
from .service import LLMService
from .prompts import PromptTemplates

__all__ = [
    'BaseLLMClient',
    'LLMResponse',
    'GeminiClient',
    'HuggingFaceClient',
    'LLMService',
    'PromptTemplates',
]
