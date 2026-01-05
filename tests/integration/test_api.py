"""
Integration tests for TraceLens API
"""

import unittest
import requests
import time
import subprocess
import os
from pathlib import Path
from tests.test_utils import (
    create_test_zip,
    create_sample_python_project,
    get_test_zip_path
)


class TestAPIIntegration(unittest.TestCase):
    """Integration tests for the API"""
    
    @classmethod
    def setUpClass(cls):
        """Start the API server for testing"""
        cls.base_url = "http://localhost:8000"
        cls.server_process = None
        
        # Try to start server (if not already running)
        try:
            # Check if server is already running
            response = requests.get(f"{cls.base_url}/health", timeout=2)
            if response.status_code == 200:
                print("Server already running")
                return
        except:
            pass
        
        # Start server in background
        try:
            script_path = Path(__file__).parent.parent / "run.sh"
            cls.server_process = subprocess.Popen(
                ["bash", str(script_path)],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                env=os.environ.copy()
            )
            # Wait for server to start
            time.sleep(3)
        except Exception as e:
            print(f"Could not start server: {e}")
            print("Please start the server manually: ./run.sh")
    
    @classmethod
    def tearDownClass(cls):
        """Stop the API server"""
        if cls.server_process:
            cls.server_process.terminate()
            cls.server_process.wait()
    
    def test_health_endpoint(self):
        """Test health check endpoint"""
        try:
            response = requests.get(f"{self.base_url}/health", timeout=5)
            self.assertEqual(response.status_code, 200)
            data = response.json()
            self.assertEqual(data["status"], "healthy")
        except requests.exceptions.RequestException as e:
            self.skipTest(f"Server not available: {e}")
    
    def test_root_endpoint(self):
        """Test root endpoint"""
        try:
            response = requests.get(f"{self.base_url}/", timeout=5)
            self.assertEqual(response.status_code, 200)
            data = response.json()
            self.assertIn("message", data)
            self.assertIn("endpoints", data)
        except requests.exceptions.RequestException as e:
            self.skipTest(f"Server not available: {e}")
    
    def test_analyze_endpoint_basic(self):
        """Test analyze endpoint with a simple project"""
        try:
            # Create test ZIP
            files = create_sample_python_project()
            zip_path = get_test_zip_path("api_test")
            create_test_zip(files, zip_path)
            
            # Prepare request
            problem_description = "Create a calculator with add and subtract functions"
            
            with open(zip_path, 'rb') as f:
                files = {
                    'code_zip': ('test_project.zip', f, 'application/zip')
                }
                data = {
                    'problem_description': problem_description
                }
                
                response = requests.post(
                    f"{self.base_url}/analyze",
                    files=files,
                    data=data,
                    timeout=30
                )
            
            self.assertEqual(response.status_code, 200)
            result = response.json()
            
            # Validate response structure
            self.assertIn("feature_analysis", result)
            self.assertIn("execution_plan_suggestion", result)
            self.assertIsInstance(result["feature_analysis"], list)
            
        except requests.exceptions.RequestException as e:
            self.skipTest(f"Server not available: {e}")
        except FileNotFoundError:
            self.skipTest("Test ZIP file not found")
    
    def test_analyze_endpoint_invalid_zip(self):
        """Test analyze endpoint with invalid ZIP"""
        try:
            # Create invalid ZIP (just a text file)
            invalid_zip_path = get_test_zip_path("invalid")
            with open(invalid_zip_path, 'w') as f:
                f.write("This is not a ZIP file")
            
            with open(invalid_zip_path, 'rb') as f:
                files = {
                    'code_zip': ('invalid.zip', f, 'application/zip')
                }
                data = {
                    'problem_description': "Test"
                }
                
                response = requests.post(
                    f"{self.base_url}/analyze",
                    files=files,
                    data=data,
                    timeout=10
                )
            
            # Should return error
            self.assertIn(response.status_code, [400, 500])
            
        except requests.exceptions.RequestException as e:
            self.skipTest(f"Server not available: {e}")
    
    def test_analyze_endpoint_empty_description(self):
        """Test analyze endpoint with empty problem description"""
        try:
            files = create_sample_python_project()
            zip_path = get_test_zip_path("empty_desc")
            create_test_zip(files, zip_path)
            
            with open(zip_path, 'rb') as f:
                files_data = {
                    'code_zip': ('test.zip', f, 'application/zip')
                }
                data = {
                    'problem_description': ""
                }
                
                response = requests.post(
                    f"{self.base_url}/analyze",
                    files=files_data,
                    data=data,
                    timeout=10
                )
            
            # Should return error
            self.assertIn(response.status_code, [400, 422])
            
        except requests.exceptions.RequestException as e:
            self.skipTest(f"Server not available: {e}")


if __name__ == '__main__':
    unittest.main()
