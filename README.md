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

## Getting Started

### Prerequisites

- Node.js 18+ or Python 3.9+
- Docker (for containerized deployment)
- LLM API key (OpenAI, Anthropic, or similar)

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd TraceLens

# Install dependencies
npm install  # or pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your LLM API key
```

### Usage

```bash
# Development mode
npm run dev  # or python -m uvicorn main:app --reload

# Production mode
npm start  # or python main.py

# Docker deployment
docker-compose up
```

### API Usage

```bash
curl -X POST http://localhost:3000/analyze \
  -F "problem_description=Create a REST API for user management" \
  -F "code_zip=@project.zip"
```

## Development

### Running Tests

```bash
npm test  # or pytest
```

### Code Style

```bash
npm run lint  # or flake8/black
```

## License

[Specify your license here]

## Contributing

[Contributing guidelines if applicable]

