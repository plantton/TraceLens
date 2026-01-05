# How to Get API Keys for LLM Testing

## 1. Gemini API Key (Google)

### Step 1: Go to Google AI Studio
Visit: https://aistudio.google.com/

### Step 2: Sign in
- Sign in with your Google account
- If you don't have an account, create one (free)

### Step 3: Get API Key
1. Click on "Get API Key" button (usually in the top right)
2. Or go directly to: https://aistudio.google.com/app/apikey
3. Click "Create API Key"
4. Select a Google Cloud project (or create a new one)
5. Copy the generated API key

### Step 4: Set Environment Variable
```bash
export GEMINI_API_KEY="your-api-key-here"
```

Or add to `.env` file:
```
GEMINI_API_KEY=your-api-key-here
```

### Pricing
- **Free tier**: Generous free tier available
- **Paid tier**: Pay-as-you-go after free tier

---

## 2. Qwen/HuggingFace API Key

### Option A: HuggingFace Inference API (Recommended for Qwen)

#### Step 1: Create HuggingFace Account
Visit: https://huggingface.co/join

#### Step 2: Get Access Token
1. Go to: https://huggingface.co/settings/tokens
2. Click "New token"
3. Give it a name (e.g., "TraceLens")
4. Select "Read" permission (sufficient for Inference API)
5. Click "Generate token"
6. **Copy the token immediately** (you won't see it again)

#### Step 3: Accept Model License (if required)
1. Go to: https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct
2. Accept the model license/terms if prompted
3. This is required before using the model via API

#### Step 4: Set Environment Variable
```bash
export HUGGINGFACE_API_KEY="your-token-here"
```

Or add to `.env` file:
```
HUGGINGFACE_API_KEY=your-token-here
```

### Option B: Qwen Official API (Alternative)

If you want to use Qwen's official API instead:

1. Visit: https://dashscope.aliyun.com/ (Alibaba Cloud)
2. Sign up for an account
3. Get API key from the dashboard
4. Set `QWEN_API_KEY` environment variable

**Note**: The current implementation uses HuggingFace Inference API, which is free and easier to set up.

---

## 3. Testing Your API Keys

### Test Gemini
```bash
# Set the key
export GEMINI_API_KEY="your-key"

# Test in Python
python -c "
from src.llm import GeminiClient
client = GeminiClient()
print('Available:', client.is_available())
"
```

### Test HuggingFace/Qwen
```bash
# Set the key
export HUGGINGFACE_API_KEY="your-token"

# Test in Python
python -c "
from src.llm import HuggingFaceClient
client = HuggingFaceClient(model='qwen')
print('Available:', client.is_available())
print('Model:', client.model_name)
"
```

### Run Tests with API Keys
```bash
# Set both keys
export GEMINI_API_KEY="your-gemini-key"
export HUGGINGFACE_API_KEY="your-hf-token"

# Run LLM tests
python -m unittest tests.unit.test_llm -v

# Run integration tests
python tests/integration/test_workflow.py
```

---

## 4. Using .env File (Recommended)

Create a `.env` file in the project root:

```bash
# .env file
GEMINI_API_KEY=your-gemini-api-key-here
HUGGINGFACE_API_KEY=your-huggingface-token-here

# Optional: Set default provider
LLM_PROVIDER=huggingface
LLM_MODEL=qwen
```

**Important**: 
- Never commit `.env` file to git (it's already in `.gitignore`)
- Keep your API keys secret
- Don't share API keys publicly

---

## 5. Quick Setup Script

You can also create a setup script:

```bash
#!/bin/bash
# setup_api_keys.sh

echo "Setting up API keys for TraceLens..."

read -p "Enter Gemini API Key (or press Enter to skip): " gemini_key
if [ ! -z "$gemini_key" ]; then
    echo "GEMINI_API_KEY=$gemini_key" >> .env
    echo "✅ Gemini API key added"
fi

read -p "Enter HuggingFace API Token (or press Enter to skip): " hf_token
if [ ! -z "$hf_token" ]; then
    echo "HUGGINGFACE_API_KEY=$hf_token" >> .env
    echo "✅ HuggingFace API token added"
fi

echo "Setup complete! Keys saved to .env file"
```

---

## 6. Free Tier Limits

### Gemini
- **Free tier**: Generous free usage
- **Rate limits**: Check Google AI Studio dashboard

### HuggingFace Inference API
- **Free tier**: ~300 requests/hour (rate-limited)
- **No credit card required**
- **Public models**: Free access
- **Private models**: May require subscription

---

## 7. Troubleshooting

### Gemini Issues
- **"API key not found"**: Make sure `GEMINI_API_KEY` is set correctly
- **"Quota exceeded"**: Check your usage in Google AI Studio
- **"Invalid API key"**: Regenerate key in AI Studio

### HuggingFace Issues
- **"401 Unauthorized"**: Check your token is correct
- **"410 Gone"**: Model may not be available, try a different model
- **"429 Too Many Requests"**: Rate limit exceeded, wait and retry
- **"Model not found"**: Accept the model license first

---

## 8. Security Best Practices

1. ✅ Use `.env` file (already in `.gitignore`)
2. ✅ Never commit API keys to git
3. ✅ Rotate keys periodically
4. ✅ Use read-only tokens when possible
5. ✅ Monitor API usage
6. ✅ Set up usage alerts if available

---

## Quick Links

- **Gemini API**: https://aistudio.google.com/app/apikey
- **HuggingFace Tokens**: https://huggingface.co/settings/tokens
- **Qwen Model**: https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct
- **HuggingFace Models**: https://huggingface.co/models
