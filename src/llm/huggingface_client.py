"""
HuggingFace Inference API client for Chinese LLMs
Supports free-tier access to models like Qwen, ChatGLM, etc.
"""

import os
import requests
from typing import Dict, Optional, Any
from .base import BaseLLMClient, LLMResponse


class HuggingFaceClient(BaseLLMClient):
    """Client for HuggingFace Inference API (supports Chinese LLMs)"""
    
    # Popular Chinese LLMs available on HuggingFace
    CHINESE_MODELS = {
        "glm-4.7": "zai-org/GLM-4.7",  # GLM-4.7 (free tier, ~300 requests/hour)
        "qwen": "Qwen/Qwen2-1.5B-Instruct",  # Alibaba's Qwen (more reliable)
        "qwen-7b": "Qwen/Qwen2.5-7B-Instruct",
        "chatglm": "THUDM/chatglm3-6b",  # ChatGLM (free tier)
        "chatglm2": "THUDM/chatglm2-6b",
        "baichuan": "baichuan-inc/Baichuan2-7B-Chat",  # Baichuan
        "yi": "01-ai/Yi-6B-Chat",  # 01.AI's Yi model
    }
    
    def __init__(self, api_key: Optional[str] = None, model: str = "qwen"):
        """
        Initialize HuggingFace client.
        
        Args:
            api_key: HuggingFace API key (or set HUGGINGFACE_API_KEY env var)
                     Can be None for public models (rate-limited)
            model: Model identifier (key from CHINESE_MODELS or full model path)
        """
        self.api_key = api_key or os.getenv("HUGGINGFACE_API_KEY")
        self.model_name = self._resolve_model_name(model)
        self.api_url = f"https://api-inference.huggingface.co/models/{self.model_name}"
        self._headers = {}
        
        if self.api_key:
            self._headers["Authorization"] = f"Bearer {self.api_key}"
    
    def _resolve_model_name(self, model: str) -> str:
        """Resolve model name to full HuggingFace model path"""
        if model in self.CHINESE_MODELS:
            return self.CHINESE_MODELS[model]
        # If it's already a full path, use it as-is
        if "/" in model:
            return model
        # Default to Qwen if unknown
        return self.CHINESE_MODELS["qwen"]
    
    def is_available(self) -> bool:
        """Check if HuggingFace client is available"""
        return True  # HuggingFace API is generally available (may be rate-limited)
    
    async def generate(self, prompt: str, **kwargs) -> str:
        """
        Generate response using HuggingFace Inference API.
        
        Args:
            prompt: Input prompt
            **kwargs: Additional parameters
                - temperature: float (default: 0.7)
                - max_new_tokens: int (default: 512)
                - return_full_text: bool (default: False)
        
        Returns:
            Generated text response
        """
        try:
            payload = {
                "inputs": prompt,
                "parameters": {
                    "temperature": kwargs.get("temperature", 0.7),
                    "max_new_tokens": kwargs.get("max_new_tokens", 512),
                    "return_full_text": kwargs.get("return_full_text", False),
                }
            }
            
            response = requests.post(
                self.api_url,
                headers=self._headers,
                json=payload,
                timeout=kwargs.get("timeout", 60)
            )
            
            response.raise_for_status()
            result = response.json()
            
            # Handle different response formats
            if isinstance(result, list) and len(result) > 0:
                if "generated_text" in result[0]:
                    return result[0]["generated_text"]
                elif "summary_text" in result[0]:
                    return result[0]["summary_text"]
                else:
                    return str(result[0])
            elif isinstance(result, dict):
                if "generated_text" in result:
                    return result["generated_text"]
                elif "summary_text" in result:
                    return result["summary_text"]
                else:
                    return str(result)
            else:
                return str(result)
        
        except requests.exceptions.RequestException as e:
            raise RuntimeError(f"HuggingFace API error: {str(e)}")
        except Exception as e:
            raise RuntimeError(f"HuggingFace API error: {str(e)}")
    
    def generate_sync(self, prompt: str, **kwargs) -> LLMResponse:
        """
        Synchronous version of generate.
        
        Args:
            prompt: Input prompt
            **kwargs: Additional parameters
        
        Returns:
            LLMResponse object
        """
        try:
            payload = {
                "inputs": prompt,
                "parameters": {
                    "temperature": kwargs.get("temperature", 0.7),
                    "max_new_tokens": kwargs.get("max_new_tokens", 512),
                    "return_full_text": kwargs.get("return_full_text", False),
                }
            }
            
            response = requests.post(
                self.api_url,
                headers=self._headers,
                json=payload,
                timeout=kwargs.get("timeout", 60)
            )
            
            response.raise_for_status()
            result = response.json()
            
            # Extract generated text
            generated_text = ""
            if isinstance(result, list) and len(result) > 0:
                if "generated_text" in result[0]:
                    generated_text = result[0]["generated_text"]
                elif "summary_text" in result[0]:
                    generated_text = result[0]["summary_text"]
                else:
                    generated_text = str(result[0])
            elif isinstance(result, dict):
                if "generated_text" in result:
                    generated_text = result["generated_text"]
                elif "summary_text" in result:
                    generated_text = result["summary_text"]
                else:
                    generated_text = str(result)
            else:
                generated_text = str(result)
            
            usage = {
                "prompt_tokens": len(prompt.split()),
            }
            
            return LLMResponse(
                content=generated_text,
                model=self.model_name,
                usage=usage
            )
        
        except requests.exceptions.RequestException as e:
            raise RuntimeError(f"HuggingFace API error: {str(e)}")
        except Exception as e:
            raise RuntimeError(f"HuggingFace API error: {str(e)}")
