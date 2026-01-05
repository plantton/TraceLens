"""
Test utilities and fixtures for TraceLens
"""

import os
import zipfile
import tempfile
from pathlib import Path
from typing import List


def create_test_zip(files: dict, zip_path: str):
    """
    Create a test ZIP file with specified files.
    
    Args:
        files: Dictionary mapping file paths to content strings
        zip_path: Path where ZIP file should be created
    """
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for file_path, content in files.items():
            zipf.writestr(file_path, content)


def create_sample_python_project() -> dict:
    """Create a sample Python project structure"""
    return {
        "main.py": """def hello_world():
    print("Hello, World!")
    return "Hello, World!"

class Calculator:
    def __init__(self):
        self.result = 0
    
    def add(self, a, b):
        return a + b
    
    def subtract(self, a, b):
        return a - b
""",
        "utils.py": """def format_name(first, last):
    return f"{first} {last}"

def calculate_total(items):
    return sum(items)
""",
        "README.md": "# Sample Python Project\n\nThis is a test project."
    }


def create_sample_javascript_project() -> dict:
    """Create a sample JavaScript project structure"""
    return {
        "index.js": """function greet(name) {
    return `Hello, ${name}!`;
}

class User {
    constructor(name, email) {
        this.name = name;
        this.email = email;
    }
    
    getInfo() {
        return `${this.name} (${this.email})`;
    }
}

module.exports = { greet, User };
""",
        "utils.js": """function add(a, b) {
    return a + b;
}

function multiply(a, b) {
    return a * b;
}

module.exports = { add, multiply };
""",
        "package.json": '{"name": "test-project", "version": "1.0.0"}'
    }


def create_sample_java_project() -> dict:
    """Create a sample Java project structure"""
    return {
        "src/main/java/App.java": """public class App {
    public static void main(String[] args) {
        System.out.println("Hello, World!");
    }
    
    public String greet(String name) {
        return "Hello, " + name + "!";
    }
}
""",
        "src/main/java/Calculator.java": """public class Calculator {
    public int add(int a, int b) {
        return a + b;
    }
    
    public int subtract(int a, int b) {
        return a - b;
    }
}
"""
    }


def get_test_zip_path(project_type: str = "python") -> str:
    """Get path to a test ZIP file"""
    test_dir = Path(__file__).parent / "fixtures"
    test_dir.mkdir(parents=True, exist_ok=True)
    return str(test_dir / f"test_{project_type}_project.zip")
