#!/bin/bash

echo "🚀 Starting Financial Crime GraphRAG Platform..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies if needed
if [ ! -f "venv/.installed" ]; then
    echo "📥 Installing backend dependencies..."
    cd backend
    pip install -r requirements.txt
    cd ..
    touch venv/.installed
fi

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "⚙️  Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env and add your GROQ_API_KEY (optional - will use Ollama if not provided)"
fi

# Create data directories
mkdir -p data/chromadb
mkdir -p data/uploads

# Check if demo data is loaded
if [ ! -f "data/financial_graph.graphml" ]; then
    echo "🌱 Loading demo data..."
    python backend/seed/seed_data.py
fi

# Check if Redis is running
if ! pgrep -x "redis-server" > /dev/null; then
    echo "⚠️  Redis is not running. Please start Redis:"
    echo "   brew services start redis  (macOS)"
    echo "   sudo systemctl start redis  (Linux)"
    echo ""
fi

# Check if Ollama is running
if ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "⚠️  Ollama is not running. Please start Ollama:"
    echo "   ollama serve"
    echo ""
fi

echo ""
echo "✅ Starting FastAPI server..."
echo "📊 API will be available at: http://localhost:8000"
echo "📖 API docs at: http://localhost:8000/docs"
echo ""

# Start the server (from parent directory to fix imports)
PYTHONPATH=. python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
