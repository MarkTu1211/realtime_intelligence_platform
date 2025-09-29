#!/usr/bin/env bash

echo "🚀 Real-time Intelligence Platform - Quick Start"
echo "================================================"

# Check Python
python --version || {
    echo "❌ Python not found! Please install Python 3.8+"
    exit 1
}

# Install dependencies
echo "📦 Installing Python dependencies..."
pip install -r requirements.txt

# Start core services (optional - for full functionality)
echo "🐳 Starting core services with Docker..."
if command -v docker-compose &> /dev/null; then
    docker-compose -f docker/docker-compose.core.yml up -d
    echo "⏳ Waiting for services to be ready..."
    sleep 10
else
    echo "⚠️  Docker Compose not found. Running in standalone mode."
fi

# Start the platform
echo "🌟 Starting Real-time Intelligence Platform..."
export PLATFORM_MODE=finance
python api/api_gateway.py &
API_PID=$!

# Wait for API to start
sleep 3

# Run demo
echo "🎬 Running finance demo..."
bash scripts/run_finance_demo.sh

# Test RAG
echo "🧠 Testing RAG service..."
curl -X POST "http://localhost:8088/api/rag/query" \
     -H "Content-Type: application/json" \
     -d '{"query": "機器震動", "top_k": 2}' | python -m json.tool

echo ""
echo "✅ Quick start completed!"
echo "🔗 API Documentation: http://localhost:8088/docs"
echo "📊 Platform Info: http://localhost:8088/info"
echo ""
echo "🛑 To stop: kill $API_PID"