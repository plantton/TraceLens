#!/bin/bash
# Run script for TraceLens API

cd "$(dirname "$0")"

# Activate virtual environment
source venv/bin/activate

# Run the FastAPI server
python main.py
