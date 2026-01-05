# TraceLens API Documentation

Complete API reference for TraceLens endpoints.

## Base URL

```
http://localhost:8000
```

## Authentication

Currently, TraceLens API does not require authentication. However, LLM API keys must be configured in environment variables.

## Endpoints

### 1. Health Check

Check if the API server is running.

**Endpoint:** `GET /health`

**Response:**
```json
{
  "status": "healthy"
}
```

**Example:**
```bash
curl http://localhost:8000/health
```

---

### 2. Root Endpoint

Get API information and available endpoints.

**Endpoint:** `GET /`

**Response:**
```json
{
  "message": "TraceLens API is running",
  "version": "1.0.0",
  "endpoints": {
    "analyze": "/analyze (POST) - Analyze code and map features to implementations"
  }
}
```

**Example:**
```bash
curl http://localhost:8000/
```

---

### 3. Analyze Code

Analyze a codebase and map features to implementation locations.

**Endpoint:** `POST /analyze`

**Content-Type:** `multipart/form-data`

**Request Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `problem_description` | string | Yes | Natural language description of project requirements |
| `code_zip` | file | Yes | ZIP archive containing source code (max 100MB) |

**Request Example:**
```bash
curl -X POST http://localhost:8000/analyze \
  -F "problem_description=Create a calculator with add and subtract functions" \
  -F "code_zip=@project.zip"
```

**Python Example:**
```python
import requests

url = "http://localhost:8000/analyze"
files = {
    'code_zip': ('project.zip', open('project.zip', 'rb'), 'application/zip')
}
data = {
    'problem_description': 'Create a calculator with add and subtract functions'
}

response = requests.post(url, files=files, data=data)
result = response.json()
```

**JavaScript Example:**
```javascript
const FormData = require('form-data');
const fs = require('fs');
const axios = require('axios');

const form = new FormData();
form.append('problem_description', 'Create a calculator');
form.append('code_zip', fs.createReadStream('project.zip'));

axios.post('http://localhost:8000/analyze', form, {
    headers: form.getHeaders()
})
.then(response => console.log(response.data));
```

**Response Format:**

**Success (200 OK):**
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

**Error Responses:**

**400 Bad Request** - Invalid input:
```json
{
  "detail": "File must be a ZIP archive (.zip)"
}
```

**400 Bad Request** - File too large:
```json
{
  "detail": "File size exceeds maximum allowed size of 100MB"
}
```

**400 Bad Request** - Empty description:
```json
{
  "detail": "problem_description cannot be empty"
}
```

**500 Internal Server Error** - Processing error:
```json
{
  "detail": "Failed to process code: [error message]"
}
```

**Response Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `feature_analysis` | array | List of identified features |
| `feature_analysis[].feature_description` | string | Description of the feature |
| `feature_analysis[].implementation_location` | array | List of code locations |
| `feature_analysis[].implementation_location[].file` | string | Relative file path |
| `feature_analysis[].implementation_location[].function` | string\|null | Function/method name |
| `feature_analysis[].implementation_location[].lines` | string | Line number range (e.g., "10-25") |
| `execution_plan_suggestion` | string | Suggestions for running the project |

## Response Models

### ImplementationLocation

```typescript
{
  file: string;           // Relative path to file
  function: string | null; // Function/method name (optional)
  lines: string;         // Line range (e.g., "10-25" or "42")
}
```

### FeatureAnalysis

```typescript
{
  feature_description: string;
  implementation_location: ImplementationLocation[];
}
```

### AnalysisResponse

```typescript
{
  feature_analysis: FeatureAnalysis[];
  execution_plan_suggestion: string;
}
```

## Error Handling

All errors follow a consistent format:

```json
{
  "detail": "Error message describing what went wrong"
}
```

### Common Error Codes

- **400 Bad Request**: Invalid input parameters
- **422 Unprocessable Entity**: Validation errors
- **500 Internal Server Error**: Server-side processing errors

## Rate Limiting

Currently, TraceLens does not implement rate limiting. However, LLM providers may have their own rate limits:

- **Gemini**: Check Google AI Studio dashboard
- **HuggingFace**: ~300 requests/hour (free tier)

## Timeouts

- **Default timeout**: 90 seconds
- **LLM processing**: May take 15-60 seconds depending on codebase size
- **File processing**: Usually < 5 seconds

## Best Practices

1. **File Size**: Keep ZIP files under 10MB for best performance
2. **Problem Description**: Be specific and descriptive
3. **Error Handling**: Always check response status codes
4. **Timeouts**: Set appropriate timeouts for large codebases
5. **Retry Logic**: Implement retry for transient errors

## Interactive API Documentation

TraceLens provides interactive API documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

These interfaces allow you to:
- Test endpoints directly
- View request/response schemas
- See example requests

## Example Workflows

### Complete Analysis Workflow

```python
import requests
import json

def analyze_codebase(zip_path, description):
    url = "http://localhost:8000/analyze"
    
    with open(zip_path, 'rb') as f:
        files = {'code_zip': (zip_path, f, 'application/zip')}
        data = {'problem_description': description}
        
        response = requests.post(url, files=files, data=data, timeout=90)
        
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"API Error: {response.status_code} - {response.text}")

# Usage
result = analyze_codebase('project.zip', 'Create a REST API')
print(json.dumps(result, indent=2))
```

### Batch Analysis

```python
import requests
from pathlib import Path

projects = [
    ('project1.zip', 'Description 1'),
    ('project2.zip', 'Description 2'),
]

results = []
for zip_file, description in projects:
    try:
        result = analyze_codebase(zip_file, description)
        results.append(result)
    except Exception as e:
        print(f"Error analyzing {zip_file}: {e}")

# Save results
with open('analysis_results.json', 'w') as f:
    json.dump(results, f, indent=2)
```

## Changelog

### Version 1.0.0
- Initial API release
- `/health` endpoint
- `/` root endpoint
- `/analyze` endpoint with LLM integration

---

For usage examples, see [Usage Guide](USAGE_GUIDE.md).
