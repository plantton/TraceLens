# TraceLens Usage Guide

Complete guide to using TraceLens for code analysis.

## Table of Contents

1. [Basic Usage](#basic-usage)
2. [API Examples](#api-examples)
3. [Understanding Results](#understanding-results)
4. [Best Practices](#best-practices)
5. [Advanced Usage](#advanced-usage)

## Basic Usage

### 1. Prepare Your Codebase

Create a ZIP file of your project:

```bash
# From your project root
zip -r project.zip . -x "*.git*" "node_modules/*" "venv/*" "__pycache__/*"
```

### 2. Write Problem Description

Describe what your codebase does in natural language:

**Good Examples:**
- "Create a REST API for user management with authentication"
- "Build a calculator with basic arithmetic operations"
- "Implement a todo list application with CRUD operations"

**Bad Examples:**
- "Code" (too vague)
- "Fix bugs" (not descriptive)
- Empty string

### 3. Send Analysis Request

```bash
curl -X POST http://localhost:8000/analyze \
  -F "problem_description=Your problem description here" \
  -F "code_zip=@project.zip"
```

## API Examples

### Example 1: Python Calculator Project

**Request:**
```bash
curl -X POST http://localhost:8000/analyze \
  -F "problem_description=Create a calculator with add, subtract, multiply, and divide functions" \
  -F "code_zip=@calculator_project.zip"
```

**Response:**
```json
{
  "feature_analysis": [
    {
      "feature_description": "Calculator addition functionality",
      "implementation_location": [
        {
          "file": "calculator.py",
          "function": "add",
          "lines": "10-15"
        }
      ]
    },
    {
      "feature_description": "Calculator subtraction functionality",
      "implementation_location": [
        {
          "file": "calculator.py",
          "function": "subtract",
          "lines": "17-22"
        }
      ]
    }
  ],
  "execution_plan_suggestion": "Run the calculator using: python calculator.py"
}
```

### Example 2: JavaScript Web Application

**Request:**
```bash
curl -X POST http://localhost:8000/analyze \
  -F "problem_description=Build a todo list web app with add, delete, and mark complete features" \
  -F "code_zip=@todo_app.zip"
```

**Response:**
```json
{
  "feature_analysis": [
    {
      "feature_description": "Todo item creation",
      "implementation_location": [
        {
          "file": "src/components/TodoForm.js",
          "function": "handleSubmit",
          "lines": "15-30"
        }
      ]
    },
    {
      "feature_description": "Todo item deletion",
      "implementation_location": [
        {
          "file": "src/components/TodoList.js",
          "function": "deleteTodo",
          "lines": "45-50"
        }
      ]
    }
  ],
  "execution_plan_suggestion": "Install dependencies: npm install, then run: npm start"
}
```

### Example 3: Multi-language Project

**Request:**
```bash
curl -X POST http://localhost:8000/analyze \
  -F "problem_description=Create a full-stack application with Python backend and React frontend" \
  -F "code_zip=@fullstack_app.zip"
```

**Response:**
```json
{
  "feature_analysis": [
    {
      "feature_description": "Backend API endpoints",
      "implementation_location": [
        {
          "file": "backend/api/routes.py",
          "function": "create_user",
          "lines": "20-35"
        }
      ]
    },
    {
      "feature_description": "Frontend user interface",
      "implementation_location": [
        {
          "file": "frontend/src/App.jsx",
          "function": "render",
          "lines": "10-50"
        }
      ]
    }
  ],
  "execution_plan_suggestion": "Backend: cd backend && python app.py, Frontend: cd frontend && npm start"
}
```

## Understanding Results

### Response Structure

```json
{
  "feature_analysis": [
    {
      "feature_description": "Description of the feature",
      "implementation_location": [
        {
          "file": "path/to/file.py",      // Relative path from project root
          "function": "function_name",     // Function or method name (optional)
          "lines": "10-25"                // Line number range
        }
      ]
    }
  ],
  "execution_plan_suggestion": "Instructions on how to run the project"
}
```

### Interpreting Results

1. **feature_description**: What the feature does (extracted by LLM)
2. **file**: Where the code is located
3. **function**: Specific function/method implementing the feature
4. **lines**: Exact line numbers where implementation exists
5. **execution_plan_suggestion**: How to run and test the project

### Example Analysis

Given this response:
```json
{
  "feature_analysis": [
    {
      "feature_description": "User authentication",
      "implementation_location": [
        {
          "file": "auth.py",
          "function": "login",
          "lines": "15-30"
        }
      ]
    }
  ]
}
```

**Interpretation:**
- Feature: User authentication
- Location: `auth.py` file
- Implementation: `login()` function
- Lines: 15-30

You can now:
- Navigate directly to the code
- Understand what each feature does
- See how features are organized

## Best Practices

### 1. Problem Description

✅ **Do:**
- Be specific: "Create a REST API for user management"
- List key features: "User registration, login, profile management"
- Mention technologies if relevant: "Python Flask API with SQLite database"

❌ **Don't:**
- Be too vague: "Make an app"
- Use technical jargon unnecessarily
- Leave it empty

### 2. Codebase Preparation

✅ **Do:**
- Include all source files
- Keep project structure intact
- Remove build artifacts (if not needed)
- Remove dependencies (node_modules, venv, etc.)

❌ **Don't:**
- Include `.git` directory (makes ZIP large)
- Include `node_modules` or `venv` (unnecessary)
- Include build outputs (dist, build, etc.)

### 3. ZIP File Size

- **Recommended**: < 10MB
- **Maximum**: 100MB (configurable)
- **Tip**: Exclude large files and dependencies

### 4. Supported Languages

TraceLens supports:
- ✅ Python (.py)
- ✅ JavaScript (.js, .jsx)
- ✅ TypeScript (.ts, .tsx)
- ✅ Java (.java)
- ✅ C/C++ (.c, .cpp, .h)
- ✅ Go (.go)
- ✅ Rust (.rs)
- ✅ Ruby (.rb)
- ✅ PHP (.php)

Other languages: Basic file structure analysis only

## Advanced Usage

### Using Different LLM Providers

Set environment variable:
```bash
export LLM_PROVIDER=gemini  # or huggingface
```

### Using Specific Models

```bash
export LLM_MODEL=gemini-2.5-flash  # For Gemini
export LLM_MODEL=qwen              # For HuggingFace
```

### Custom Configuration

Create `.env` file:
```bash
# LLM Configuration
LLM_PROVIDER=gemini
LLM_MODEL=gemini-2.5-flash
GEMINI_API_KEY=your-key

# Server Configuration
HOST=0.0.0.0
PORT=8000
DEBUG=True

# File Processing
MAX_FILE_SIZE_MB=100
```

### Programmatic Usage

```python
from src.processors import CodeProcessor
from src.llm import LLMService

# Process ZIP file
processor = CodeProcessor()
with open('project.zip', 'rb') as f:
    structure = processor.process_zip(f.read())

# Analyze with LLM
llm_service = LLMService(provider='gemini')
result = llm_service.analyze_code_sync(
    problem_description="Your description",
    code_structure=structure
)

# Use results
for feature in result['feature_analysis']:
    print(feature['feature_description'])
```

## Common Use Cases

### 1. Code Review Preparation

Analyze a codebase to understand its structure before review:
```bash
curl -X POST http://localhost:8000/analyze \
  -F "problem_description=Review this codebase for security issues" \
  -F "code_zip=@project.zip"
```

### 2. Onboarding New Developers

Help new team members understand codebase:
```bash
curl -X POST http://localhost:8000/analyze \
  -F "problem_description=Explain the main features and architecture" \
  -F "code_zip=@project.zip"
```

### 3. Documentation Generation

Generate feature documentation:
```bash
curl -X POST http://localhost:8000/analyze \
  -F "problem_description=List all features and their implementations" \
  -F "code_zip=@project.zip" > features.json
```

### 4. Legacy Code Analysis

Understand old codebases:
```bash
curl -X POST http://localhost:8000/analyze \
  -F "problem_description=Analyze this legacy codebase and map features" \
  -F "code_zip=@legacy_project.zip"
```

## Tips and Tricks

1. **Iterative Analysis**: Start with broad descriptions, then refine
2. **Multiple Requests**: Analyze different aspects separately
3. **Save Results**: Store JSON responses for later reference
4. **Combine with Git**: Use with git blame to see who wrote what
5. **CI/CD Integration**: Automate analysis in your pipeline

## Troubleshooting

See [Troubleshooting Guide](TROUBLESHOOTING.md) for common issues and solutions.

---

For API reference, see [API Documentation](API_DOCUMENTATION.md).
