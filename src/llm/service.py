"""
LLM Service orchestrator
"""

import json
import re
from typing import List, Dict, Optional, Any
from .base import BaseLLMClient
from .gemini_client import GeminiClient
from .huggingface_client import HuggingFaceClient
from .prompts import PromptTemplates
from src.processors import CodeStructure


class LLMService:
    """Service for orchestrating LLM interactions"""
    
    def __init__(self, provider: str = "gemini", **kwargs):
        """
        Initialize LLM service.
        
        Args:
            provider: LLM provider ("gemini" or "huggingface")
            **kwargs: Provider-specific configuration
        """
        self.provider = provider.lower()
        self.client: Optional[BaseLLMClient] = None
        
        if self.provider == "gemini":
            self.client = GeminiClient(
                api_key=kwargs.get("api_key"),
                model=kwargs.get("model", "gemini-pro")
            )
        elif self.provider == "huggingface":
            self.client = HuggingFaceClient(
                api_key=kwargs.get("api_key"),
                model=kwargs.get("model", "qwen")
            )
        else:
            raise ValueError(f"Unsupported LLM provider: {provider}")
    
    def is_available(self) -> bool:
        """Check if LLM service is available"""
        return self.client is not None and self.client.is_available()
    
    async def extract_features(self, problem_description: str) -> List[str]:
        """
        Extract features from problem description.
        
        Args:
            problem_description: Natural language description
        
        Returns:
            List of feature descriptions
        """
        if not self.is_available():
            raise RuntimeError("LLM service is not available")
        
        prompt = PromptTemplates.feature_extraction_prompt(problem_description)
        
        try:
            response = await self.client.generate(prompt, temperature=0.3)
            features = self._parse_features_response(response)
            return features
        except Exception as e:
            raise RuntimeError(f"Failed to extract features: {str(e)}")
    
    async def analyze_code(
        self,
        problem_description: str,
        features: List[str],
        code_structure: CodeStructure
    ) -> Dict[str, Any]:
        """
        Analyze code and map features to implementation locations.
        
        Args:
            problem_description: Original problem description
            features: List of extracted features
            code_structure: Parsed code structure
        
        Returns:
            Dictionary with feature_analysis and execution_plan_suggestion
        """
        if not self.is_available():
            raise RuntimeError("LLM service is not available")
        
        prompt = PromptTemplates.code_analysis_prompt(
            problem_description,
            features,
            code_structure
        )
        
        try:
            response = await self.client.generate(prompt, temperature=0.2, max_new_tokens=2048)
            analysis = self._parse_analysis_response(response)
            return analysis
        except Exception as e:
            raise RuntimeError(f"Failed to analyze code: {str(e)}")
    
    def _parse_features_response(self, response: str) -> List[str]:
        """Parse features from LLM response"""
        # Try to extract JSON array
        json_match = re.search(r'\[.*?\]', response, re.DOTALL)
        if json_match:
            try:
                features = json.loads(json_match.group(0))
                if isinstance(features, list):
                    return [str(f) for f in features]
            except json.JSONDecodeError:
                pass
        
        # Fallback: extract numbered list items
        features = []
        lines = response.split('\n')
        for line in lines:
            line = line.strip()
            # Match numbered items (1., 2., etc.) or bullet points (-, •)
            if re.match(r'^(\d+\.|[-•])\s+', line):
                feature = re.sub(r'^(\d+\.|[-•])\s+', '', line)
                if feature:
                    features.append(feature)
        
        # If still no features, split by newlines and filter
        if not features:
            features = [line.strip() for line in response.split('\n') if line.strip()]
        
        return features[:20]  # Limit to 20 features
    
    def _parse_analysis_response(self, response: str) -> Dict[str, Any]:
        """Parse analysis response from LLM"""
        # Try to extract JSON object
        json_match = re.search(r'\{.*\}', response, re.DOTALL)
        if json_match:
            try:
                analysis = json.loads(json_match.group(0))
                if isinstance(analysis, dict):
                    # Validate structure
                    if "feature_analysis" not in analysis:
                        analysis["feature_analysis"] = []
                    if "execution_plan_suggestion" not in analysis:
                        analysis["execution_plan_suggestion"] = "Unable to generate execution plan."
                    return analysis
            except json.JSONDecodeError:
                pass
        
        # Fallback: return basic structure
        return {
            "feature_analysis": [],
            "execution_plan_suggestion": response[:500] if response else "Unable to generate execution plan."
        }
    
    def analyze_code_sync(
        self,
        problem_description: str,
        code_structure: CodeStructure
    ) -> Dict[str, Any]:
        """
        Synchronous version that combines feature extraction and code analysis.
        
        Args:
            problem_description: Problem description
            code_structure: Parsed code structure
        
        Returns:
            Dictionary with feature_analysis and execution_plan_suggestion
        """
        if not self.is_available():
            raise RuntimeError("LLM service is not available")
        
        # Extract features
        feature_prompt = PromptTemplates.feature_extraction_prompt(problem_description)
        try:
            feature_response = self.client.generate_sync(feature_prompt, temperature=0.3)
            features = self._parse_features_response(feature_response.content)
        except Exception as e:
            print(f"Warning: Failed to extract features, using fallback: {e}")
            features = [problem_description]  # Fallback
        
        # Analyze code
        analysis_prompt = PromptTemplates.code_analysis_prompt(
            problem_description,
            features,
            code_structure
        )
        
        try:
            analysis_response = self.client.generate_sync(
                analysis_prompt,
                temperature=0.2,
                max_new_tokens=2048
            )
            analysis = self._parse_analysis_response(analysis_response.content)
            return analysis
        except Exception as e:
            raise RuntimeError(f"Failed to analyze code: {str(e)}")
