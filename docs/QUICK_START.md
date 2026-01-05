# TraceLens Quick Start Guide

Get up and running with TraceLens in 5 minutes!

## Prerequisites

- Python 3.9 or higher
- pip (Python package manager)
- (Optional) Docker for containerized deployment

## Installation

### Step 1: Clone the Repository

```bash
git clone <repository-url>
cd TraceLens
```

### Step 2: Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Set Up API Keys

Run the interactive setup script:

```bash
./setup_api_keys.sh
```

Or manually create a `.env` file:

```bash
# .env
GEMINI_API_KEY=your-gemini-api-key
HUGGINGFACE_API_KEY=your-huggingface-token
LLM_PROVIDER=gemini  # or huggingface
```

**Get API Keys:**
- **Gemini**: https://aistudio.google.com/app/apikey
- **HuggingFace**: https://huggingface.co/settings/tokens

See [API Keys Setup Guide](docs/API_KEYS_SETUP.md) for detailed instructions.

### Step 5: Start the Server

```bash
# Option 1: Using the run script
./run.sh

# Option 2: Direct Python
python main.py

# Option 3: Using uvicorn directly
uvicorn src.api.main:app --reload
```

The server will start on `http://localhost:8000`

## Verify Installation

### Check Health

```bash
curl http://localhost:8000/health
```

Expected response:
```json
{"status": "healthy"}
```

### View API Documentation

Open your browser and visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## First Analysis

### Using cURL

```bash
curl -X POST http://localhost:8000/analyze \
  -F "problem_description=Create a calculator with add and subtract functions" \
  -F "code_zip=@your_project.zip"
```

### Using Python

```python
import requests

url = "http://localhost:8000/analyze"
files = {
    'code_zip': ('project.zip', open('your_project.zip', 'rb'), 'application/zip')
}
data = {
    'problem_description': 'Create a calculator with add and subtract functions'
}

response = requests.post(url, files=files, data=data)
result = response.json()

print("Features found:", len(result['feature_analysis']))
for feature in result['feature_analysis']:
    print(f"- {feature['feature_description']}")
```

### Using JavaScript/Node.js

```javascript
const FormData = require('form-data');
const fs = require('fs');
const axios = require('axios');

const form = new FormData();
form.append('problem_description', 'Create a calculator with add and subtract functions');
form.append('code_zip', fs.createReadStream('your_project.zip'));

axios.post('http://localhost:8000/analyze', form, {
    headers: form.getHeaders()
})
.then(response => {
    console.log('Features found:', response.data.feature_analysis.length);
    response.data.feature_analysis.forEach(feature => {
        console.log(`- ${feature.feature_description}`);
    });
})
.catch(error => {
    console.error('Error:', error.message);
});
```

## Next Steps

- Read the [Usage Guide](docs/USAGE_GUIDE.md) for detailed examples
- Check the [API Documentation](docs/API_DOCUMENTATION.md) for all endpoints
- Review the [Configuration Guide](docs/CONFIGURATION.md) for advanced settings

## Troubleshooting

### Server won't start

- Check if port 8000 is available: `lsof -i :8000`
- Verify Python version: `python --version` (should be 3.9+)
- Check dependencies: `pip list | grep fastapi`

### LLM not working

- Verify API keys are set: `echo $GEMINI_API_KEY`
- Check `.env` file exists and has correct keys
- Test API keys: See [API Keys Setup Guide](docs/API_KEYS_SETUP.md)

### Import errors

- Make sure virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt`

## Getting Help

- Check the [FAQ](docs/FAQ.md)
- Review [Troubleshooting Guide](docs/TROUBLESHOOTING.md)
- Open an issue on GitHub

---

**Congratulations!** You're ready to use TraceLens! 🎉
