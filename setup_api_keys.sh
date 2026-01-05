#!/bin/bash
# setup_api_keys.sh - Interactive script to set up API keys

echo "=========================================="
echo "TraceLens API Keys Setup"
echo "=========================================="
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "Creating .env file..."
    touch .env
fi

echo "This script will help you set up API keys for LLM testing."
echo "You can skip any key by pressing Enter."
echo ""

# Gemini API Key
read -p "Enter Gemini API Key (get it from https://aistudio.google.com/app/apikey): " gemini_key
if [ ! -z "$gemini_key" ]; then
    # Remove existing GEMINI_API_KEY if present
    sed -i '/^GEMINI_API_KEY=/d' .env 2>/dev/null
    echo "GEMINI_API_KEY=$gemini_key" >> .env
    echo "✅ Gemini API key added to .env"
else
    echo "⏭️  Skipped Gemini API key"
fi

echo ""

# HuggingFace API Token
read -p "Enter HuggingFace API Token (get it from https://huggingface.co/settings/tokens): " hf_token
if [ ! -z "$hf_token" ]; then
    # Remove existing HUGGINGFACE_API_KEY if present
    sed -i '/^HUGGINGFACE_API_KEY=/d' .env 2>/dev/null
    echo "HUGGINGFACE_API_KEY=$hf_token" >> .env
    echo "✅ HuggingFace API token added to .env"
else
    echo "⏭️  Skipped HuggingFace API token"
fi

echo ""

# LLM Provider preference
read -p "Set default LLM provider (gemini/huggingface) [default: huggingface]: " provider
if [ ! -z "$provider" ]; then
    sed -i '/^LLM_PROVIDER=/d' .env 2>/dev/null
    echo "LLM_PROVIDER=$provider" >> .env
    echo "✅ Default provider set to: $provider"
fi

echo ""
echo "=========================================="
echo "Setup complete!"
echo "=========================================="
echo ""
echo "Your API keys have been saved to .env file"
echo "The .env file is already in .gitignore and won't be committed."
echo ""
echo "To test your setup, run:"
echo "  python -m unittest tests.unit.test_llm -v"
echo ""
