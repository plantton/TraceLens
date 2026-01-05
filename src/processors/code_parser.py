"""
Code parsers for different programming languages
"""

import ast
import re
from pathlib import Path
from typing import List, Optional
from .models import CodeFile, Function, Class, CodeLocation, Language


class BaseParser:
    """Base class for code parsers"""
    
    def parse(self, file_path: Path, content: str) -> CodeFile:
        """
        Parse a code file and extract structure.
        
        Args:
            file_path: Path to the file
            content: File content as string
        
        Returns:
            CodeFile object with parsed structure
        """
        raise NotImplementedError


class PythonParser(BaseParser):
    """Parser for Python files using AST"""
    
    def parse(self, file_path: Path, content: str) -> CodeFile:
        """Parse Python file using AST"""
        try:
            tree = ast.parse(content, filename=str(file_path))
        except SyntaxError:
            # If parsing fails, return basic file info
            return CodeFile(
                path=str(file_path),
                relative_path=str(file_path),
                language=Language.PYTHON,
                total_lines=len(content.splitlines()),
                file_size=len(content.encode('utf-8'))
            )
        
        functions: List[Function] = []
        classes: List[Class] = []
        
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                func = self._parse_function(node, content)
                if func:
                    functions.append(func)
            elif isinstance(node, ast.ClassDef):
                cls = self._parse_class(node, content)
                if cls:
                    classes.append(cls)
        
        # Get relative path
        relative_path = str(file_path)
        
        return CodeFile(
            path=str(file_path),
            relative_path=relative_path,
            language=Language.PYTHON,
            functions=functions,
            classes=classes,
            total_lines=len(content.splitlines()),
            file_size=len(content.encode('utf-8'))
        )
    
    def _parse_function(self, node: ast.FunctionDef, content: str) -> Optional[Function]:
        """Parse a function definition"""
        # Get function name
        name = node.name
        
        # Get parameters
        params = []
        for arg in node.args.args:
            param_name = arg.arg
            if arg.annotation:
                param_name += f": {ast.unparse(arg.annotation) if hasattr(ast, 'unparse') else 'Any'}"
            params.append(param_name)
        
        # Get return type
        return_type = None
        if node.returns:
            return_type = ast.unparse(node.returns) if hasattr(ast, 'unparse') else None
        
        # Get docstring
        docstring = ast.get_docstring(node)
        
        # Get line numbers
        start_line = node.lineno
        end_line = node.end_lineno if hasattr(node, 'end_lineno') else start_line
        
        return Function(
            name=name,
            location=CodeLocation(start_line, end_line),
            parameters=params,
            return_type=return_type,
            docstring=docstring
        )
    
    def _parse_class(self, node: ast.ClassDef, content: str) -> Optional[Class]:
        """Parse a class definition"""
        name = node.name
        
        # Get base classes
        base_classes = []
        for base in node.bases:
            if isinstance(base, ast.Name):
                base_classes.append(base.id)
            elif hasattr(ast, 'unparse'):
                base_classes.append(ast.unparse(base))
        
        # Get docstring
        docstring = ast.get_docstring(node)
        
        # Get methods
        methods: List[Function] = []
        for item in node.body:
            if isinstance(item, ast.FunctionDef):
                method = self._parse_function(item, content)
                if method:
                    methods.append(method)
        
        # Get line numbers
        start_line = node.lineno
        end_line = node.end_lineno if hasattr(node, 'end_lineno') else start_line
        
        return Class(
            name=name,
            location=CodeLocation(start_line, end_line),
            methods=methods,
            docstring=docstring,
            base_classes=base_classes
        )


class JavaScriptParser(BaseParser):
    """Parser for JavaScript/TypeScript files using regex"""
    
    def parse(self, file_path: Path, content: str) -> CodeFile:
        """Parse JavaScript/TypeScript file using regex patterns"""
        language = Language.JAVASCRIPT
        if file_path.suffix in ['.ts', '.tsx']:
            language = Language.TYPESCRIPT
        
        functions: List[Function] = []
        classes: List[Class] = []
        lines = content.splitlines()
        
        # Parse functions (function declarations and arrow functions)
        functions.extend(self._parse_function_declarations(content, lines))
        functions.extend(self._parse_arrow_functions(content, lines))
        functions.extend(self._parse_method_definitions(content, lines))
        
        # Parse classes
        classes.extend(self._parse_classes(content, lines))
        
        return CodeFile(
            path=str(file_path),
            relative_path=str(file_path),
            language=language,
            functions=functions,
            classes=classes,
            total_lines=len(lines),
            file_size=len(content.encode('utf-8'))
        )
    
    def _parse_function_declarations(self, content: str, lines: List[str]) -> List[Function]:
        """Parse function declarations: function name() {}"""
        functions = []
        pattern = r'function\s+(\w+)\s*\([^)]*\)\s*\{'
        
        for match in re.finditer(pattern, content):
            name = match.group(1)
            start_line = content[:match.start()].count('\n') + 1
            # Find closing brace (simplified)
            end_line = self._find_closing_brace(content, match.end(), start_line)
            
            functions.append(Function(
                name=name,
                location=CodeLocation(start_line, end_line),
                parameters=self._extract_parameters(match.group(0))
            ))
        
        return functions
    
    def _parse_arrow_functions(self, content: str, lines: List[str]) -> List[Function]:
        """Parse arrow functions: const name = () => {}"""
        functions = []
        pattern = r'(?:const|let|var)\s+(\w+)\s*=\s*\([^)]*\)\s*=>'
        
        for match in re.finditer(pattern, content):
            name = match.group(1)
            start_line = content[:match.start()].count('\n') + 1
            end_line = self._find_closing_brace(content, match.end(), start_line)
            
            functions.append(Function(
                name=name,
                location=CodeLocation(start_line, end_line),
                parameters=self._extract_parameters(match.group(0))
            ))
        
        return functions
    
    def _parse_method_definitions(self, content: str, lines: List[str]) -> List[Function]:
        """Parse method definitions: methodName() {}"""
        functions = []
        pattern = r'(\w+)\s*\([^)]*\)\s*\{'
        
        for match in re.finditer(pattern, content):
            # Skip if it's a function declaration
            if match.start() > 0 and content[match.start()-6:match.start()].strip() == 'function':
                continue
            
            name = match.group(1)
            start_line = content[:match.start()].count('\n') + 1
            end_line = self._find_closing_brace(content, match.end(), start_line)
            
            functions.append(Function(
                name=name,
                location=CodeLocation(start_line, end_line),
                parameters=self._extract_parameters(match.group(0))
            ))
        
        return functions
    
    def _parse_classes(self, content: str, lines: List[str]) -> List[Class]:
        """Parse class definitions: class Name {}"""
        classes = []
        pattern = r'class\s+(\w+)(?:\s+extends\s+(\w+))?\s*\{'
        
        for match in re.finditer(pattern, content):
            name = match.group(1)
            base_class = match.group(2) if match.group(2) else None
            start_line = content[:match.start()].count('\n') + 1
            end_line = self._find_closing_brace(content, match.end(), start_line)
            
            base_classes = [base_class] if base_class else []
            
            classes.append(Class(
                name=name,
                location=CodeLocation(start_line, end_line),
                base_classes=base_classes,
                methods=[]  # Methods are parsed separately
            ))
        
        return classes
    
    def _extract_parameters(self, signature: str) -> List[str]:
        """Extract parameter names from function signature"""
        params_match = re.search(r'\(([^)]*)\)', signature)
        if not params_match:
            return []
        
        params_str = params_match.group(1).strip()
        if not params_str:
            return []
        
        # Split by comma and extract parameter names
        params = []
        for param in params_str.split(','):
            param = param.strip()
            # Extract name (before = or :)
            name = re.split(r'[=:]', param)[0].strip()
            if name:
                params.append(name)
        
        return params
    
    def _find_closing_brace(self, content: str, start_pos: int, start_line: int) -> int:
        """Find the line number of the closing brace"""
        depth = 1
        pos = start_pos
        
        while pos < len(content) and depth > 0:
            if content[pos] == '{':
                depth += 1
            elif content[pos] == '}':
                depth -= 1
            pos += 1
        
        return content[:pos].count('\n') + 1


class JavaParser(BaseParser):
    """Parser for Java files using regex"""
    
    def parse(self, file_path: Path, content: str) -> CodeFile:
        """Parse Java file"""
        functions: List[Function] = []
        classes: List[Class] = []
        lines = content.splitlines()
        
        # Parse classes
        classes.extend(self._parse_classes(content, lines))
        
        # Parse methods
        functions.extend(self._parse_methods(content, lines))
        
        return CodeFile(
            path=str(file_path),
            relative_path=str(file_path),
            language=Language.JAVA,
            functions=functions,
            classes=classes,
            total_lines=len(lines),
            file_size=len(content.encode('utf-8'))
        )
    
    def _parse_classes(self, content: str, lines: List[str]) -> List[Class]:
        """Parse class definitions"""
        classes = []
        pattern = r'(?:public|private|protected)?\s*class\s+(\w+)(?:\s+extends\s+(\w+))?(?:\s+implements\s+[^{]+)?\s*\{'
        
        for match in re.finditer(pattern, content):
            name = match.group(1)
            base_class = match.group(2) if match.group(2) else None
            start_line = content[:match.start()].count('\n') + 1
            end_line = self._find_closing_brace(content, match.end(), start_line)
            
            base_classes = [base_class] if base_class else []
            
            classes.append(Class(
                name=name,
                location=CodeLocation(start_line, end_line),
                base_classes=base_classes,
                methods=[]
            ))
        
        return classes
    
    def _parse_methods(self, content: str, lines: List[str]) -> List[Function]:
        """Parse method definitions"""
        functions = []
        pattern = r'(?:public|private|protected|static)?\s*(?:\w+\s+)*(\w+)\s+(\w+)\s*\([^)]*\)\s*\{'
        
        for match in re.finditer(pattern, content):
            return_type = match.group(1)
            name = match.group(2)
            start_line = content[:match.start()].count('\n') + 1
            end_line = self._find_closing_brace(content, match.end(), start_line)
            
            functions.append(Function(
                name=name,
                location=CodeLocation(start_line, end_line),
                return_type=return_type,
                parameters=self._extract_parameters(match.group(0))
            ))
        
        return functions
    
    def _extract_parameters(self, signature: str) -> List[str]:
        """Extract parameter names from method signature"""
        params_match = re.search(r'\(([^)]*)\)', signature)
        if not params_match:
            return []
        
        params_str = params_match.group(1).strip()
        if not params_str:
            return []
        
        params = []
        for param in params_str.split(','):
            param = param.strip()
            # Extract name (last word before space)
            parts = param.split()
            if parts:
                name = parts[-1]
                params.append(name)
        
        return params
    
    def _find_closing_brace(self, content: str, start_pos: int, start_line: int) -> int:
        """Find the line number of the closing brace"""
        depth = 1
        pos = start_pos
        
        while pos < len(content) and depth > 0:
            if content[pos] == '{':
                depth += 1
            elif content[pos] == '}':
                depth -= 1
            pos += 1
        
        return content[:pos].count('\n') + 1


class GenericParser(BaseParser):
    """Generic parser for unsupported languages (basic file info only)"""
    
    def __init__(self, language: Language):
        self.language = language
    
    def parse(self, file_path: Path, content: str) -> CodeFile:
        """Parse file with minimal information"""
        return CodeFile(
            path=str(file_path),
            relative_path=str(file_path),
            language=self.language,
            total_lines=len(content.splitlines()),
            file_size=len(content.encode('utf-8'))
        )
