"""
Unit tests for File Processing Module
"""

import unittest
import tempfile
from pathlib import Path
from tests.test_utils import (
    create_test_zip,
    create_sample_python_project,
    create_sample_javascript_project,
    create_sample_java_project,
    get_test_zip_path
)
from src.processors import CodeProcessor, CodeStructure, Language


class TestZipExtraction(unittest.TestCase):
    """Test ZIP extraction functionality"""
    
    def setUp(self):
        self.processor = CodeProcessor()
    
    def test_python_project_extraction(self):
        """Test extracting a Python project"""
        # Create test ZIP
        files = create_sample_python_project()
        zip_path = get_test_zip_path("python")
        create_test_zip(files, zip_path)
        
        # Read ZIP content
        with open(zip_path, 'rb') as f:
            zip_content = f.read()
        
        # Process ZIP
        structure = self.processor.process_zip(zip_content)
        
        # Assertions
        self.assertIsInstance(structure, CodeStructure)
        self.assertGreater(structure.total_files, 0)
        self.assertIn(Language.PYTHON, structure.languages)
        
        # Check for specific files
        file_paths = [f.relative_path for f in structure.files]
        self.assertTrue(any('main.py' in path for path in file_paths))
    
    def test_javascript_project_extraction(self):
        """Test extracting a JavaScript project"""
        files = create_sample_javascript_project()
        zip_path = get_test_zip_path("javascript")
        create_test_zip(files, zip_path)
        
        with open(zip_path, 'rb') as f:
            zip_content = f.read()
        
        structure = self.processor.process_zip(zip_content)
        
        self.assertIsInstance(structure, CodeStructure)
        self.assertIn(Language.JAVASCRIPT, structure.languages)
    
    def test_java_project_extraction(self):
        """Test extracting a Java project"""
        files = create_sample_java_project()
        zip_path = get_test_zip_path("java")
        create_test_zip(files, zip_path)
        
        with open(zip_path, 'rb') as f:
            zip_content = f.read()
        
        structure = self.processor.process_zip(zip_content)
        
        self.assertIsInstance(structure, CodeStructure)
        self.assertIn(Language.JAVA, structure.languages)
    
    def tearDown(self):
        self.processor.cleanup()


class TestCodeParsing(unittest.TestCase):
    """Test code parsing functionality"""
    
    def setUp(self):
        self.processor = CodeProcessor()
    
    def test_python_function_parsing(self):
        """Test parsing Python functions"""
        files = {"test.py": """def hello():
    return "world"

def add(a, b):
    return a + b
"""}
        zip_path = get_test_zip_path("python_funcs")
        create_test_zip(files, zip_path)
        
        with open(zip_path, 'rb') as f:
            zip_content = f.read()
        
        structure = self.processor.process_zip(zip_content)
        
        # Find the test.py file
        test_file = None
        for f in structure.files:
            if 'test.py' in f.relative_path:
                test_file = f
                break
        
        self.assertIsNotNone(test_file)
        self.assertGreaterEqual(len(test_file.functions), 2)
        
        # Check function names
        func_names = [f.name for f in test_file.functions]
        self.assertIn("hello", func_names)
        self.assertIn("add", func_names)
    
    def test_python_class_parsing(self):
        """Test parsing Python classes"""
        files = {"test.py": """class Calculator:
    def __init__(self):
        self.result = 0
    
    def add(self, a, b):
        return a + b
"""}
        zip_path = get_test_zip_path("python_class")
        create_test_zip(files, zip_path)
        
        with open(zip_path, 'rb') as f:
            zip_content = f.read()
        
        structure = self.processor.process_zip(zip_content)
        
        test_file = None
        for f in structure.files:
            if 'test.py' in f.relative_path:
                test_file = f
                break
        
        self.assertIsNotNone(test_file)
        self.assertGreaterEqual(len(test_file.classes), 1)
        self.assertEqual(test_file.classes[0].name, "Calculator")
        self.assertGreaterEqual(len(test_file.classes[0].methods), 2)
    
    def tearDown(self):
        self.processor.cleanup()


class TestLanguageDetection(unittest.TestCase):
    """Test language detection"""
    
    def setUp(self):
        self.processor = CodeProcessor()
    
    def test_python_detection(self):
        """Test Python language detection"""
        files = {"main.py": "print('hello')"}
        zip_path = get_test_zip_path("detect_python")
        create_test_zip(files, zip_path)
        
        with open(zip_path, 'rb') as f:
            zip_content = f.read()
        
        structure = self.processor.process_zip(zip_content)
        self.assertIn(Language.PYTHON, structure.languages)
    
    def test_javascript_detection(self):
        """Test JavaScript language detection"""
        files = {"app.js": "console.log('hello');"}
        zip_path = get_test_zip_path("detect_js")
        create_test_zip(files, zip_path)
        
        with open(zip_path, 'rb') as f:
            zip_content = f.read()
        
        structure = self.processor.process_zip(zip_content)
        self.assertIn(Language.JAVASCRIPT, structure.languages)
    
    def tearDown(self):
        self.processor.cleanup()


if __name__ == '__main__':
    unittest.main()
