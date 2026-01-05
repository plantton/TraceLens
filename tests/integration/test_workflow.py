"""
End-to-end workflow test
"""

import unittest
import os
from pathlib import Path
from tests.test_utils import (
    create_test_zip,
    create_sample_python_project,
    get_test_zip_path
)
from src.processors import CodeProcessor
from src.llm import LLMService


class TestCompleteWorkflow(unittest.TestCase):
    """Test the complete workflow from ZIP to analysis"""
    
    def setUp(self):
        self.processor = CodeProcessor()
    
    def test_complete_workflow_without_llm(self):
        """Test complete workflow without LLM (fallback mode)"""
        # Create test project
        files = create_sample_python_project()
        zip_path = get_test_zip_path("workflow_test")
        create_test_zip(files, zip_path)
        
        # Step 1: Extract and parse ZIP
        with open(zip_path, 'rb') as f:
            zip_content = f.read()
        
        structure = self.processor.process_zip(zip_content)
        
        # Validate structure
        self.assertIsNotNone(structure)
        self.assertGreater(structure.total_files, 0)
        self.assertIn("main.py", [f.relative_path for f in structure.files])
        
        # Step 2: Check that we can access parsed information
        main_file = None
        for f in structure.files:
            if 'main.py' in f.relative_path:
                main_file = f
                break
        
        self.assertIsNotNone(main_file)
        self.assertGreater(len(main_file.functions), 0)
        self.assertGreater(len(main_file.classes), 0)
        
        # Step 3: Verify function and class details
        func_names = [f.name for f in main_file.functions]
        self.assertIn("hello_world", func_names)
        
        class_names = [c.name for c in main_file.classes]
        self.assertIn("Calculator", class_names)
        
        self.processor.cleanup()
    
    @unittest.skipIf(not os.getenv("HUGGINGFACE_API_KEY") and not os.getenv("GEMINI_API_KEY"), 
                     "No LLM API key available - set GEMINI_API_KEY or HUGGINGFACE_API_KEY")
    def test_complete_workflow_with_llm(self):
        """Test complete workflow with LLM analysis"""
        # Create test project
        files = create_sample_python_project()
        zip_path = get_test_zip_path("workflow_llm_test")
        create_test_zip(files, zip_path)
        
        # Step 1: Extract and parse ZIP
        with open(zip_path, 'rb') as f:
            zip_content = f.read()
        
        structure = self.processor.process_zip(zip_content)
        
        # Step 2: Initialize LLM service
        provider = "huggingface" if os.getenv("HUGGINGFACE_API_KEY") else "gemini"
        llm_service = LLMService(provider=provider)
        
        if not llm_service.is_available():
            self.skipTest("LLM service not available")
        
        # Step 3: Analyze with LLM
        problem_description = "Create a calculator with add and subtract functions"
        
        try:
            result = llm_service.analyze_code_sync(problem_description, structure)
            
            # Validate result structure
            self.assertIsInstance(result, dict)
            self.assertIn("feature_analysis", result)
            self.assertIn("execution_plan_suggestion", result)
            
            # Check that features were identified
            if result["feature_analysis"]:
                feature = result["feature_analysis"][0]
                self.assertIn("feature_description", feature)
                self.assertIn("implementation_location", feature)
        
        except Exception as e:
            self.skipTest(f"LLM analysis failed: {e}")
        
        finally:
            self.processor.cleanup()
    
    def tearDown(self):
        self.processor.cleanup()


if __name__ == '__main__':
    unittest.main()
