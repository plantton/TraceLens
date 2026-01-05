# TraceLens

An AI-powered code analysis agent that analyzes source code and generates structured reports mapping features to their implementation locations.

## Overview

TraceLens is an intelligent code analysis system that takes a problem description and a codebase as input, then produces a detailed JSON report identifying where each feature is implemented in the code. The system leverages Large Language Models (LLMs) to understand natural language requirements and map them to specific code locations.

## Features

- **Code Analysis**: Automatically analyzes uploaded codebases to understand structure and functionality
- **Feature Mapping**: Maps natural language requirements to specific code locations (files, functions, line ranges)
- **Structured Reports**: Generates comprehensive JSON reports with implementation details
- **Execution Guidance**: Provides suggestions on how to run and test the analyzed project
- **Dynamic Verification** (Bonus): Generates and executes unit tests to verify feature correctness

## Implementation Blueprint

Based on the requirements in `test_readme.md`, here is the implementation blueprint for TraceLens:

### 1. Core Architecture

#### 1.1 API Service Layer
- **Technology**: Node.js (Express) or Python (FastAPI)
- **Endpoint**: POST endpoint accepting `multipart/form-data`
- **Input Fields**:
  - `problem_description` (string): Natural language description of project requirements
  - `code_zip` (file): ZIP archive containing complete source code
- **Output**: JSON response with feature analysis report

#### 1.2 File Processing Module
- **ZIP Extraction**: Extract and decompress uploaded code archives
- **File System Navigation**: Traverse directory structure
- **Code Parsing**: 
  - Identify file types and languages
  - Extract file paths, functions, classes, and line numbers
  - Build code structure representation

#### 1.3 LLM Integration Layer
- **LLM Client**: Integration with LLM API (OpenAI, Anthropic, or similar)
- **Prompt Engineering**:
  - Feature extraction prompt: Parse `problem_description` to identify distinct features
  - Code analysis prompt: Analyze code structure and map features to implementations
  - Location identification: Identify specific files, functions, and line ranges
- **Response Parsing**: Extract structured data from LLM responses

#### 1.4 Report Generation Module
- **JSON Structure Builder**: Construct the required JSON report format
- **Feature Analysis**: Organize features with their implementation locations
- **Execution Plan**: Generate suggestions for running the project

### 2. Core Workflow (Must Implement)

```
1. Receive multipart/form-data request
   ↓
2. Extract problem_description and code_zip
   ↓
3. Decompress and parse code_zip
   ↓
4. Build code structure representation
   ↓
5. Send to LLM for analysis:
   - Parse problem_description → extract features
   - Analyze code → map features to code locations
   ↓
6. Generate JSON report:
   {
     "feature_analysis": [
       {
         "feature_description": "...",
         "implementation_location": [
           {
             "file": "...",
             "function": "...",
             "lines": "..."
           }
         ]
       }
     ],
     "execution_plan_suggestion": "..."
   }
   ↓
7. Return JSON response
```

### 3. Bonus Features (Optional)

#### 3.1 Test Generation Module
- **Test Code Generation**: Use LLM to generate unit tests for identified features
- **Test Framework Detection**: Identify testing framework used in codebase
- **Test Code Formatting**: Generate tests in appropriate format (Jest, Mocha, pytest, etc.)

#### 3.2 Test Execution Environment
- **Isolated Execution**: Set up sandboxed environment for running tests
- **Dependency Installation**: Automatically install project dependencies
- **Test Runner**: Execute generated tests and capture results
- **Result Reporting**: Include test execution results in JSON response

#### 3.3 Enhanced JSON Report Structure
```json
{
  "feature_analysis": [...],
  "execution_plan_suggestion": "...",
  "functional_verification": {
    "generated_test_code": "...",
    "execution_result": {
      "tests_passed": true/false,
      "log": "..."
    }
  }
}
```

### 4. Technical Components

#### 4.1 File Processing
- **Libraries**: 
  - Node.js: `adm-zip`, `fs-extra`
  - Python: `zipfile`, `pathlib`
- **Code Parsing**:
  - AST parsing for supported languages
  - Regex-based extraction for unsupported languages
  - Language detection and appropriate parsers

#### 4.2 LLM Integration
- **API Client**: OpenAI SDK, Anthropic SDK, or similar
- **Prompt Templates**: Structured prompts for consistent analysis
- **Error Handling**: Retry logic, fallback strategies
- **Token Management**: Efficient prompt design to minimize costs

#### 4.3 Code Analysis Strategy
- **Multi-pass Analysis**:
  1. First pass: Understand overall code structure
  2. Second pass: Extract features from problem description
  3. Third pass: Map features to code locations
- **Context Window Management**: Handle large codebases efficiently
- **Incremental Analysis**: Process code in chunks if needed

### 5. Error Handling & Edge Cases

- **Invalid ZIP files**: Validate and handle corrupted archives
- **Empty codebases**: Handle projects with no code
- **Unsupported languages**: Graceful degradation
- **LLM API failures**: Retry logic and error responses
- **Large files**: Streaming and chunking strategies
- **Malformed problem descriptions**: Validation and clarification requests

### 6. Deployment Strategy

#### Option A: Docker Deployment (Recommended)
- **Dockerfile**: Multi-stage build for optimized image size
- **docker-compose.yml**: Service orchestration
- **Environment Variables**: LLM API keys, configuration
- **Volume Mounts**: For temporary file storage

#### Option B: N8N Workflow
- **Workflow JSON**: Complete n8n workflow definition
- **Node Configuration**: HTTP endpoints, LLM nodes, file processing
- **Setup Instructions**: Import and configuration guide

### 7. Project Structure (Proposed)

```
TraceLens/
├── src/
│   ├── api/              # API routes and handlers
│   ├── processors/       # File and code processing
│   ├── llm/              # LLM integration and prompts
│   ├── analyzers/        # Code analysis logic
│   ├── generators/       # Report and test generation
│   └── utils/            # Utility functions
├── tests/                # Unit and integration tests
├── docker/               # Docker configuration
├── docs/                 # Additional documentation
├── Dockerfile
├── docker-compose.yml
├── .env.example
├── package.json / requirements.txt
└── README.md
```

### 8. Key Design Considerations

#### 8.1 Prompt Engineering
- **Feature Extraction**: Clear prompts to identify distinct features from problem description
- **Code Mapping**: Detailed prompts to accurately locate implementations
- **Context Preservation**: Maintain context across multiple LLM calls
- **Output Formatting**: Structured prompts to ensure JSON compliance

#### 8.2 Performance Optimization
- **Caching**: Cache code structure analysis for repeated requests
- **Parallel Processing**: Process multiple files concurrently
- **Streaming**: Stream large responses
- **Resource Management**: Efficient memory and CPU usage

#### 8.3 Code Quality
- **Modular Design**: Separate concerns for maintainability
- **Type Safety**: TypeScript or type hints for reliability
- **Error Handling**: Comprehensive error handling and logging
- **Testing**: Unit tests for core functionality
- **Documentation**: Inline comments and API documentation

### 9. Evaluation Criteria Alignment

The implementation should address:
- **Task Completion**: Full implementation of core requirements
- **Bonus Features**: Dynamic test generation and execution
- **Code Quality**: Clean, maintainable, well-documented code
- **Design Depth**: Thoughtful prompt engineering, workflow design, error handling

## Quick Start

### Option 1: Docker (Recommended)

```bash
# Clone repository
git clone <repository-url>
cd TraceLens

# Create .env file with API keys
cp .env.example .env
# Edit .env and add your API keys

# Build and run with Docker Compose
docker-compose up -d

# Verify
curl http://localhost:8000/health
```

See [Docker Deployment Guide](docs/DOCKER_DEPLOYMENT.md) for details.

### Option 2: Local Installation

### Prerequisites

- Python 3.9 or higher
- pip (Python package manager)

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd TraceLens

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up API keys (interactive)
./setup_api_keys.sh
```

### Get API Keys

**Gemini (Recommended):**
1. Visit: https://aistudio.google.com/app/apikey
2. Sign in and create API key
3. Add to `.env` file: `GEMINI_API_KEY=your-key`

**HuggingFace (Optional, Free Tier):**
1. Visit: https://huggingface.co/settings/tokens
2. Create account and generate token
3. Add to `.env` file: `HUGGINGFACE_API_KEY=your-token`

See [API Keys Setup Guide](docs/API_KEYS_SETUP.md) for detailed instructions.

### Start the Server

```bash
# Option 1: Using run script
./run.sh

# Option 2: Direct Python
python main.py

# Option 3: Using uvicorn
uvicorn src.api.main:app --reload
```

Server will start on `http://localhost:8000`

### Verify Installation

```bash
# Health check
curl http://localhost:8000/health

# View API docs
# Open browser: http://localhost:8000/docs
```

### First Analysis

```bash
curl -X POST http://localhost:8000/analyze \
  -F "problem_description=Create a calculator with add and subtract functions" \
  -F "code_zip=@your_project.zip"
```

## Documentation

- **[Quick Start Guide](docs/QUICK_START.md)** - Get started in 5 minutes
- **[Docker Deployment Guide](docs/DOCKER_DEPLOYMENT.md)** - Deploy with Docker
- **[Usage Guide](docs/USAGE_GUIDE.md)** - Complete usage examples and best practices
- **[API Documentation](docs/API_DOCUMENTATION.md)** - Complete API reference
- **[Configuration Guide](docs/CONFIGURATION.md)** - Configuration options and settings
- **[API Keys Setup](docs/API_KEYS_SETUP.md)** - How to get and configure API keys

## Project Structure

```
TraceLens/
├── src/
│   ├── api/              # FastAPI application and endpoints
│   ├── processors/       # File processing and code parsing
│   ├── llm/              # LLM integration (Gemini, HuggingFace)
│   ├── analyzers/        # Code analysis logic
│   ├── generators/        # Report generation
│   └── utils/            # Utility functions
├── tests/                # Test suite (unit, integration)
├── docs/                 # Documentation
├── main.py               # Application entry point
├── requirements.txt      # Python dependencies
├── run.sh                # Server startup script
└── setup_api_keys.sh     # API key setup script
```

## API Endpoints

### Health Check
```bash
GET /health
```

### Root Endpoint
```bash
GET /
```

### Analyze Code
```bash
POST /analyze
Content-Type: multipart/form-data

Parameters:
- problem_description (string): Natural language description
- code_zip (file): ZIP archive of source code
```

See [API Documentation](docs/API_DOCUMENTATION.md) for complete details.

## Example Response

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
    }
  ],
  "execution_plan_suggestion": "Run the calculator using: python calculator.py"
}
```

## Supported Languages

- ✅ Python (.py)
- ✅ JavaScript (.js, .jsx)
- ✅ TypeScript (.ts, .tsx)
- ✅ Java (.java)
- ✅ C/C++ (.c, .cpp, .h)
- ✅ Go (.go)
- ✅ Rust (.rs)
- ✅ Ruby (.rb)
- ✅ PHP (.php)

Other languages: Basic file structure analysis

## LLM Providers

### Gemini (Google)
- **Default provider**
- Free tier available
- Fast and reliable
- Models: gemini-2.5-flash, gemini-2.5-pro

### HuggingFace
- **Free tier available** (~300 requests/hour)
- Supports Chinese LLMs (Qwen, ChatGLM, Baichuan, Yi)
- Models: qwen, chatglm, glm-4.7, baichuan, yi

## Testing

```bash
# Run all tests
python tests/run_tests.py

# Run unit tests only
python tests/run_tests.py --unit

# Run integration tests only
python tests/run_tests.py --integration

# Run specific test
python -m unittest tests.unit.test_processors -v
```

## Development

### Running in Development Mode

```bash
# With auto-reload
uvicorn src.api.main:app --reload

# Or use run script
./run.sh
```

### Code Style

The project follows Python PEP 8 style guidelines.

## Deployment

### Docker Deployment (Recommended)

```bash
# Using Docker Compose
docker-compose up -d

# Using Docker directly
docker build -t tracelens:latest .
docker run -p 8000:8000 --env-file .env tracelens:latest
```

See [Docker Deployment Guide](docs/DOCKER_DEPLOYMENT.md) for complete instructions.

### Local Deployment

```bash
# Start server
./run.sh

# Or with uvicorn
uvicorn src.api.main:app --reload
```

## Configuration

Create a `.env` file in the project root:

```bash
# LLM Configuration
LLM_PROVIDER=gemini
GEMINI_API_KEY=your-key
HUGGINGFACE_API_KEY=your-token

# Server Configuration
HOST=0.0.0.0
PORT=8000
DEBUG=True

# File Processing
MAX_FILE_SIZE_MB=100
```

See [Configuration Guide](docs/CONFIGURATION.md) for all options.

## Troubleshooting

### Server won't start
- Check if port 8000 is available
- Verify Python version (3.9+)
- Check dependencies: `pip list | grep fastapi`

### LLM not working
- Verify API keys in `.env` file
- Test API keys: See [API Keys Setup](docs/API_KEYS_SETUP.md)
- Check provider configuration

### Import errors
- Activate virtual environment
- Reinstall dependencies: `pip install -r requirements.txt`

## Architecture

TraceLens consists of three main modules:

1. **API Service Layer** - FastAPI application handling HTTP requests
2. **File Processing Module** - ZIP extraction, code parsing, structure building
3. **LLM Integration Layer** - Feature extraction and code analysis using LLMs

## Technology Stack

- **Framework**: FastAPI
- **LLM Providers**: Google Gemini, HuggingFace Inference API
- **Code Parsing**: AST (Python), Regex (JavaScript, Java, etc.)
- **Testing**: unittest, pytest-compatible

## License

[Specify your license here]

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Acknowledgments

- Google Gemini API
- HuggingFace Inference API
- FastAPI framework
- All open-source contributors

---

**Ready to analyze your codebase?** Start with the [Quick Start Guide](docs/QUICK_START.md)!

