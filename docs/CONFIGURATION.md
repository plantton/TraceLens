# TraceLens Configuration Guide

Complete guide to configuring TraceLens for your needs.

## Table of Contents

1. [Environment Variables](#environment-variables)
2. [LLM Provider Configuration](#llm-provider-configuration)
3. [Server Configuration](#server-configuration)
4. [File Processing Configuration](#file-processing-configuration)
5. [Advanced Configuration](#advanced-configuration)

## Environment Variables

TraceLens uses environment variables for configuration. You can set them in:

1. `.env` file (recommended)
2. System environment variables
3. Command line

### Creating .env File

Create a `.env` file in the project root:

```bash
# Copy from example (if exists)
cp .env.example .env

# Or create manually
touch .env
```

**Important**: The `.env` file is already in `.gitignore` and won't be committed.

## LLM Provider Configuration

### Gemini Configuration

**Required:**
```bash
GEMINI_API_KEY=your-gemini-api-key-here
```

**Optional:**
```bash
LLM_PROVIDER=gemini
LLM_MODEL=gemini-2.5-flash  # Default: gemini-2.5-flash
```

**Available Models:**
- `gemini-2.5-flash` (default, fast)
- `gemini-2.5-pro` (more capable)
- `gemini-2.0-flash`
- `gemini-pro-latest`

**Get API Key:**
1. Visit: https://aistudio.google.com/app/apikey
2. Sign in with Google account
3. Create API key
4. Copy to `.env` file

### HuggingFace Configuration

**Optional (works without key, but rate-limited):**
```bash
HUGGINGFACE_API_KEY=your-huggingface-token-here
```

**Optional:**
```bash
LLM_PROVIDER=huggingface
LLM_MODEL=qwen  # Default: qwen
```

**Available Models:**
- `qwen` - Qwen2-1.5B-Instruct (default)
- `qwen-7b` - Qwen2.5-7B-Instruct
- `glm-4.7` - GLM-4.7 (may be unavailable)
- `chatglm` - ChatGLM3-6B
- `chatglm2` - ChatGLM2-6B
- `baichuan` - Baichuan2-7B-Chat
- `yi` - Yi-6B-Chat

**Get API Token:**
1. Visit: https://huggingface.co/join
2. Create account
3. Go to: https://huggingface.co/settings/tokens
4. Create new token (Read permission)
5. Copy to `.env` file

### Switching Providers

Set `LLM_PROVIDER` environment variable:

```bash
# Use Gemini (default)
LLM_PROVIDER=gemini

# Use HuggingFace
LLM_PROVIDER=huggingface
```

The system will automatically use the appropriate API key.

## Server Configuration

### Basic Configuration

```bash
# Host address (default: 0.0.0.0)
HOST=0.0.0.0

# Port number (default: 8000)
PORT=8000

# Debug mode (default: True)
DEBUG=True
```

### Production Configuration

```bash
# Production settings
HOST=0.0.0.0
PORT=8000
DEBUG=False

# Enable logging
LOG_LEVEL=INFO
```

### Development Configuration

```bash
# Development settings
HOST=127.0.0.1
PORT=8000
DEBUG=True

# Auto-reload on code changes
RELOAD=True
```

## File Processing Configuration

### File Size Limits

```bash
# Maximum ZIP file size in MB (default: 100)
MAX_FILE_SIZE_MB=100
```

### Temporary Directory

```bash
# Directory for temporary file extraction (default: ./temp)
TEMP_DIR=./temp
```

**Note**: Temporary files are automatically cleaned up after processing.

## Advanced Configuration

### Complete .env Example

```bash
# ============================================
# LLM Configuration
# ============================================
LLM_PROVIDER=gemini
LLM_MODEL=gemini-2.5-flash
GEMINI_API_KEY=your-gemini-api-key-here
HUGGINGFACE_API_KEY=your-huggingface-token-here

# ============================================
# Server Configuration
# ============================================
HOST=0.0.0.0
PORT=8000
DEBUG=True

# ============================================
# File Processing Configuration
# ============================================
MAX_FILE_SIZE_MB=100
TEMP_DIR=./temp

# ============================================
# Optional: Logging
# ============================================
LOG_LEVEL=INFO
```

### Configuration Priority

Configuration is loaded in this order (later overrides earlier):

1. Default values (hardcoded)
2. `.env` file
3. System environment variables
4. Command line arguments

### Verifying Configuration

Check your configuration:

```bash
# Load environment
source venv/bin/activate
export $(cat .env | grep -v '^#' | xargs)

# Verify LLM configuration
python -c "
from src.llm import LLMService
import os
print('Provider:', os.getenv('LLM_PROVIDER', 'gemini'))
print('Model:', os.getenv('LLM_MODEL', 'default'))
service = LLMService()
print('Available:', service.is_available())
"
```

## Configuration by Use Case

### Quick Testing

```bash
# Minimal configuration
GEMINI_API_KEY=your-key
```

### Production Deployment

```bash
# Production configuration
LLM_PROVIDER=gemini
GEMINI_API_KEY=your-key
HOST=0.0.0.0
PORT=8000
DEBUG=False
MAX_FILE_SIZE_MB=50
```

### Development

```bash
# Development configuration
LLM_PROVIDER=gemini
GEMINI_API_KEY=your-key
HOST=127.0.0.1
PORT=8000
DEBUG=True
```

### Free Tier Usage

```bash
# Use HuggingFace free tier
LLM_PROVIDER=huggingface
LLM_MODEL=qwen
# HUGGINGFACE_API_KEY optional (rate-limited without it)
```

## Troubleshooting Configuration

### LLM Not Working

1. **Check API keys:**
   ```bash
   echo $GEMINI_API_KEY
   echo $HUGGINGFACE_API_KEY
   ```

2. **Verify .env file:**
   ```bash
   cat .env
   ```

3. **Test LLM service:**
   ```bash
   python -c "from src.llm import LLMService; s=LLMService(); print(s.is_available())"
   ```

### Server Won't Start

1. **Check port availability:**
   ```bash
   lsof -i :8000
   ```

2. **Change port:**
   ```bash
   export PORT=8080
   python main.py
   ```

### Configuration Not Loading

1. **Verify .env location:**
   - Must be in project root
   - Same directory as `main.py`

2. **Check file permissions:**
   ```bash
   ls -la .env
   ```

3. **Load manually:**
   ```bash
   export $(cat .env | grep -v '^#' | xargs)
   ```

## Security Best Practices

1. ✅ **Never commit .env file** (already in .gitignore)
2. ✅ **Use environment variables in production**
3. ✅ **Rotate API keys periodically**
4. ✅ **Use read-only tokens when possible**
5. ✅ **Set DEBUG=False in production**
6. ✅ **Limit file size in production**

## Configuration Examples

### Docker Environment

```bash
# docker-compose.yml
environment:
  - LLM_PROVIDER=gemini
  - GEMINI_API_KEY=${GEMINI_API_KEY}
  - PORT=8000
  - DEBUG=False
```

### Systemd Service

```ini
[Service]
Environment="LLM_PROVIDER=gemini"
Environment="GEMINI_API_KEY=your-key"
Environment="PORT=8000"
Environment="DEBUG=False"
```

### Kubernetes ConfigMap

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: tracelens-config
data:
  LLM_PROVIDER: "gemini"
  PORT: "8000"
  DEBUG: "false"
```

---

For more information, see:
- [Quick Start Guide](QUICK_START.md)
- [API Documentation](API_DOCUMENTATION.md)
- [Usage Guide](USAGE_GUIDE.md)
