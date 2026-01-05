"""
Language detection utility
"""

from pathlib import Path
from typing import Optional, List
from .models import Language


class LanguageDetector:
    """Detects programming language from file extension and content"""
    
    # File extension to language mapping
    EXTENSION_MAP = {
        # Python
        '.py': Language.PYTHON,
        '.pyw': Language.PYTHON,
        
        # JavaScript/TypeScript
        '.js': Language.JAVASCRIPT,
        '.jsx': Language.JAVASCRIPT,
        '.mjs': Language.JAVASCRIPT,
        '.ts': Language.TYPESCRIPT,
        '.tsx': Language.TYPESCRIPT,
        
        # Java
        '.java': Language.JAVA,
        
        # C/C++
        '.c': Language.C,
        '.cpp': Language.CPP,
        '.cc': Language.CPP,
        '.cxx': Language.CPP,
        '.h': Language.CPP,
        '.hpp': Language.CPP,
        
        # Go
        '.go': Language.GO,
        
        # Rust
        '.rs': Language.RUST,
        
        # Ruby
        '.rb': Language.RUBY,
        
        # PHP
        '.php': Language.PHP,
    }
    
    # Code file patterns (files that should be parsed)
    CODE_FILE_PATTERNS = {
        Language.PYTHON: ['.py', '.pyw'],
        Language.JAVASCRIPT: ['.js', '.jsx', '.mjs'],
        Language.TYPESCRIPT: ['.ts', '.tsx'],
        Language.JAVA: ['.java'],
        Language.CPP: ['.c', '.cpp', '.cc', '.cxx', '.h', '.hpp'],
        Language.C: ['.c', '.h'],
        Language.GO: ['.go'],
        Language.RUST: ['.rs'],
        Language.RUBY: ['.rb'],
        Language.PHP: ['.php'],
    }
    
    @classmethod
    def detect_from_extension(cls, file_path: str) -> Language:
        """
        Detect language from file extension.
        
        Args:
            file_path: Path to the file
        
        Returns:
            Detected Language enum
        """
        path = Path(file_path)
        extension = path.suffix.lower()
        return cls.EXTENSION_MAP.get(extension, Language.UNKNOWN)
    
    @classmethod
    def is_code_file(cls, file_path: str) -> bool:
        """
        Check if a file is a code file that should be parsed.
        
        Args:
            file_path: Path to the file
        
        Returns:
            True if file should be parsed, False otherwise
        """
        language = cls.detect_from_extension(file_path)
        return language != Language.UNKNOWN
    
    @classmethod
    def get_supported_extensions(cls) -> List[str]:
        """Get list of all supported file extensions"""
        return list(cls.EXTENSION_MAP.keys())
