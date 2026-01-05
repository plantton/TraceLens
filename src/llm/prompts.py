"""
Prompt templates for LLM interactions
"""

from typing import List, Dict
from src.processors import CodeStructure, CodeFile, Function, Class


class PromptTemplates:
    """Templates for LLM prompts"""
    
    @staticmethod
    def feature_extraction_prompt(problem_description: str) -> str:
        """
        Generate prompt for extracting features from problem description.
        
        Args:
            problem_description: Natural language description of requirements
        
        Returns:
            Formatted prompt string
        """
        return f"""You are a software analysis expert. Analyze the following problem description and identify all distinct features that need to be implemented.

Problem Description:
{problem_description}

Please extract and list all distinct features. For each feature, provide a clear, concise description of what needs to be implemented.

Format your response as a JSON array of feature descriptions. Each feature should be a separate item in the array.

Example format:
[
  "User authentication and login functionality",
  "REST API endpoints for user CRUD operations",
  "Database schema for storing user information",
  "Password hashing and security features"
]

Now, extract the features from the problem description above:"""
    
    @staticmethod
    def code_analysis_prompt(
        problem_description: str,
        features: List[str],
        code_structure: CodeStructure
    ) -> str:
        """
        Generate prompt for analyzing code and mapping features to locations.
        
        Args:
            problem_description: Original problem description
            features: List of extracted features
            code_structure: Parsed code structure
        
        Returns:
            Formatted prompt string
        """
        # Build code summary
        code_summary = PromptTemplates._build_code_summary(code_structure)
        
        # Build features list
        features_text = "\n".join([f"{i+1}. {feature}" for i, feature in enumerate(features)])
        
        return f"""You are a code analysis expert. Analyze the provided codebase and map each feature to its implementation locations.

Problem Description:
{problem_description}

Features to Map:
{features_text}

Codebase Structure:
{code_summary}

For each feature, identify where it is implemented in the codebase. Provide:
1. File paths (relative to project root)
2. Function/class names
3. Line number ranges

Format your response as a JSON object with the following structure:
{{
  "feature_analysis": [
    {{
      "feature_description": "Feature description",
      "implementation_location": [
        {{
          "file": "path/to/file.py",
          "function": "function_name",
          "lines": "10-25"
        }}
      ]
    }}
  ],
  "execution_plan_suggestion": "Suggestions on how to run and test this project"
}}

If a feature is not found in the code, indicate that in the implementation_location with an empty array or a note.

Now, analyze the codebase and map the features:"""
    
    @staticmethod
    def _build_code_summary(code_structure: CodeStructure) -> str:
        """Build a summary of the code structure for the prompt"""
        summary_parts = []
        
        summary_parts.append(f"Total Files: {code_structure.total_files}")
        summary_parts.append(f"Total Lines: {code_structure.total_lines}")
        summary_parts.append(f"Languages: {', '.join([lang.value for lang in code_structure.languages])}")
        summary_parts.append("")
        
        # Group files by language
        for language in code_structure.languages:
            files = code_structure.get_files_by_language(language)
            summary_parts.append(f"\n{language.value.upper()} Files ({len(files)} files):")
            
            for code_file in files[:20]:  # Limit to first 20 files per language
                file_info = f"  - {code_file.relative_path} ({code_file.total_lines} lines)"
                
                # Add functions
                if code_file.functions:
                    func_names = [f.name for f in code_file.functions[:5]]
                    if len(code_file.functions) > 5:
                        func_names.append(f"... and {len(code_file.functions) - 5} more")
                    file_info += f"\n    Functions: {', '.join(func_names)}"
                
                # Add classes
                if code_file.classes:
                    class_names = [c.name for c in code_file.classes[:5]]
                    if len(code_file.classes) > 5:
                        class_names.append(f"... and {len(code_file.classes) - 5} more")
                    file_info += f"\n    Classes: {', '.join(class_names)}"
                
                summary_parts.append(file_info)
            
            if len(files) > 20:
                summary_parts.append(f"  ... and {len(files) - 20} more files")
        
        return "\n".join(summary_parts)
    
    @staticmethod
    def detailed_code_context(code_file: CodeFile) -> str:
        """Generate detailed context for a specific code file"""
        context = [f"File: {code_file.relative_path}"]
        context.append(f"Language: {code_file.language.value}")
        context.append(f"Lines: {code_file.total_lines}")
        context.append("")
        
        if code_file.classes:
            context.append("Classes:")
            for cls in code_file.classes:
                context.append(f"  - {cls.name} (lines {cls.location})")
                if cls.methods:
                    method_names = [m.name for m in cls.methods]
                    context.append(f"    Methods: {', '.join(method_names)}")
        
        if code_file.functions:
            context.append("Functions:")
            for func in code_file.functions:
                params = ", ".join(func.parameters) if func.parameters else "()"
                context.append(f"  - {func.name}{params} (lines {func.location})")
        
        return "\n".join(context)
