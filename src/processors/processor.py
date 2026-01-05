"""
Main code processor that orchestrates ZIP extraction and code parsing
"""

from pathlib import Path
from typing import List, Set, Dict
import os

from .zip_extractor import ZipExtractor
from .language_detector import LanguageDetector
from .code_parser import (
    PythonParser,
    JavaScriptParser,
    JavaParser,
    GenericParser,
    BaseParser
)
from .models import CodeStructure, CodeFile, Language


class CodeProcessor:
    """Main processor for extracting and parsing codebases"""
    
    def __init__(self):
        self.zip_extractor = ZipExtractor()
        self.language_detector = LanguageDetector()
        self.parsers: Dict[Language, BaseParser] = {
            Language.PYTHON: PythonParser(),
            Language.JAVASCRIPT: JavaScriptParser(),
            Language.TYPESCRIPT: JavaScriptParser(),  # Uses same parser
            Language.JAVA: JavaParser(),
            # Add more parsers as needed
        }
    
    def process_zip(self, zip_content: bytes, base_path: Path = None) -> CodeStructure:
        """
        Process a ZIP file and extract code structure.
        
        Args:
            zip_content: Binary content of the ZIP file
            base_path: Optional base path for extraction
        
        Returns:
            CodeStructure object with parsed code information
        """
        # Extract ZIP file
        extract_path = self.zip_extractor.extract(zip_content, base_path)
        
        try:
            # Build code structure
            code_structure = self._build_structure(extract_path)
            return code_structure
        finally:
            # Cleanup is handled by context manager or manually
            pass
    
    def _build_structure(self, root_path: Path) -> CodeStructure:
        """
        Build code structure from extracted directory.
        
        Args:
            root_path: Path to the root of extracted code
        
        Returns:
            CodeStructure object
        """
        files: List[CodeFile] = []
        languages: Set[Language] = set()
        
        # Find the actual project root (skip single top-level directory if present)
        project_root = self._find_project_root(root_path)
        
        # Traverse and parse all code files
        for file_path in self._find_code_files(project_root):
            try:
                # Detect language
                language = self.language_detector.detect_from_extension(str(file_path))
                
                if language == Language.UNKNOWN:
                    continue
                
                languages.add(language)
                
                # Read file content
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                except UnicodeDecodeError:
                    # Skip binary files
                    continue
                except Exception:
                    # Skip files that can't be read
                    continue
                
                # Get parser for language
                parser = self.parsers.get(language)
                if not parser:
                    parser = GenericParser(language)
                
                # Parse file
                code_file = parser.parse(file_path, content)
                
                # Update relative path
                code_file.relative_path = str(file_path.relative_to(project_root))
                
                files.append(code_file)
                
            except Exception as e:
                # Skip files that fail to parse
                print(f"Warning: Failed to parse {file_path}: {e}")
                continue
        
        # Build code structure
        structure = CodeStructure(
            files=files,
            languages=list(languages),
            total_files=len(files),
            total_lines=sum(f.total_lines for f in files)
        )
        
        return structure
    
    def _find_project_root(self, root_path: Path) -> Path:
        """
        Find the actual project root.
        If ZIP contains a single top-level directory, use that as root.
        Otherwise, use the extraction directory as root.
        """
        entries = [e for e in root_path.iterdir() if e.is_dir() and not e.name.startswith('.')]
        
        # If there's exactly one directory and it's not empty, use it as root
        if len(entries) == 1:
            return entries[0]
        
        return root_path
    
    def _find_code_files(self, root_path: Path) -> List[Path]:
        """
        Find all code files in the directory tree.
        
        Args:
            root_path: Root directory to search
        
        Returns:
            List of Path objects for code files
        """
        code_files = []
        
        # Directories to skip
        skip_dirs = {
            '__pycache__', '.git', '.svn', '.hg', 'node_modules',
            '.venv', 'venv', 'env', '.env', 'dist', 'build',
            '.idea', '.vscode', '.vs', 'target', 'bin', 'obj'
        }
        
        for root, dirs, files in os.walk(root_path):
            # Remove skip directories from dirs list to prevent traversal
            dirs[:] = [d for d in dirs if d not in skip_dirs and not d.startswith('.')]
            
            for file in files:
                file_path = Path(root) / file
                
                # Check if it's a code file
                if self.language_detector.is_code_file(str(file_path)):
                    code_files.append(file_path)
        
        return code_files
    
    def cleanup(self):
        """Clean up temporary files"""
        self.zip_extractor.cleanup()
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.cleanup()
