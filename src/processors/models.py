"""
Code structure representation models
"""

from typing import List, Optional, Dict
from dataclasses import dataclass, field
from enum import Enum


class Language(Enum):
    """Supported programming languages"""
    PYTHON = "python"
    JAVASCRIPT = "javascript"
    TYPESCRIPT = "typescript"
    JAVA = "java"
    CPP = "cpp"
    C = "c"
    GO = "go"
    RUST = "rust"
    RUBY = "ruby"
    PHP = "php"
    UNKNOWN = "unknown"


@dataclass
class CodeLocation:
    """Represents a code location with line numbers"""
    start_line: int
    end_line: int
    
    def __str__(self) -> str:
        if self.start_line == self.end_line:
            return str(self.start_line)
        return f"{self.start_line}-{self.end_line}"


@dataclass
class Function:
    """Represents a function in code"""
    name: str
    location: CodeLocation
    parameters: List[str] = field(default_factory=list)
    return_type: Optional[str] = None
    docstring: Optional[str] = None


@dataclass
class Class:
    """Represents a class in code"""
    name: str
    location: CodeLocation
    methods: List[Function] = field(default_factory=list)
    docstring: Optional[str] = None
    base_classes: List[str] = field(default_factory=list)


@dataclass
class CodeFile:
    """Represents a parsed code file"""
    path: str
    relative_path: str
    language: Language
    functions: List[Function] = field(default_factory=list)
    classes: List[Class] = field(default_factory=list)
    total_lines: int = 0
    file_size: int = 0
    
    def get_all_functions(self) -> List[Function]:
        """Get all functions including methods in classes"""
        all_functions = self.functions.copy()
        for cls in self.classes:
            all_functions.extend(cls.methods)
        return all_functions


@dataclass
class CodeStructure:
    """Represents the complete structure of a codebase"""
    files: List[CodeFile] = field(default_factory=list)
    languages: List[Language] = field(default_factory=list)
    total_files: int = 0
    total_lines: int = 0
    
    def get_files_by_language(self, language: Language) -> List[CodeFile]:
        """Get all files of a specific language"""
        return [f for f in self.files if f.language == language]
    
    def get_file_by_path(self, path: str) -> Optional[CodeFile]:
        """Get a file by its relative path"""
        for file in self.files:
            if file.relative_path == path:
                return file
        return None
