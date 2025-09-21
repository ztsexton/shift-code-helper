#!/bin/bash

# SHIFT Code Tracker - Build and Run Script

echo "🚀 Starting SHIFT Code Tracker Setup..."

# Create data directory if it doesn't exist
mkdir -p data

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv .venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source .venv/bin/activate

# Install dependencies
echo "📚 Installing dependencies..."
pip install -r requirements.txt

# Run tests
echo "🧪 Running tests..."
python -m pytest tests/ -v --cov=app --cov-report=html --cov-report=term-missing

# Check test results
if [ $? -eq 0 ]; then
    echo "✅ All tests passed!"
    
    # Start the application
    echo "🌟 Starting SHIFT Code Tracker API..."
    echo "🌐 API will be available at: http://localhost:8000"
    echo "📖 API documentation at: http://localhost:8000/docs"
    echo "🔍 Health check at: http://localhost:8000/health"
    echo ""
    echo "Press Ctrl+C to stop the server"
    
    uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
else
    echo "❌ Tests failed! Please fix the issues before running the application."
    exit 1
fi
