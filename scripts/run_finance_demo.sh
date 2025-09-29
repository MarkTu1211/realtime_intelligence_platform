#!/usr/bin/env bash
set -e

echo "🚀 [Finance Demo] Starting finance data simulation..."

BASE_URL="http://localhost:8088"
SYMBOL="BTCUSDT"

# Check if API is running
echo "📡 Checking API connectivity..."
curl -s -f "${BASE_URL}/health" > /dev/null || {
    echo "❌ API not running! Please start with: python api/api_gateway.py"
    exit 1
}

echo "✅ API is running"

# Send finance mock events
echo "📈 Sending finance mock events for ${SYMBOL}..."
for i in $(seq 1 20); do
    # Generate realistic price movement
    BASE_PRICE=45000
    RANDOM_CHANGE=$(python -c "import random; print(random.uniform(-1000, 1000))")
    PRICE=$(python -c "print(${BASE_PRICE} + ${RANDOM_CHANGE})")
    
    VOLUME=$(python -c "import random; print(int(random.uniform(100, 1000)))")
    
    echo "  📊 Event $i: Price=${PRICE}, Volume=${VOLUME}"
    
    # Send price event
    curl -s -X POST "${BASE_URL}/api/ingest/simple?domain=finance&entity=${SYMBOL}&value=${PRICE}&event_type=price_update" > /dev/null
    
    # Send volume event occasionally
    if [ $((i % 3)) -eq 0 ]; then
        curl -s -X POST "${BASE_URL}/api/ingest/simple?domain=finance&entity=${SYMBOL}&value=${VOLUME}&event_type=volume_update" > /dev/null
    fi
    
    sleep 0.5
done

echo ""
echo "✨ Demo events sent! Now querying features..."
sleep 2

# Query computed features
echo "🔍 Querying finance features for ${SYMBOL}:"
curl -s "${BASE_URL}/api/features/finance/${SYMBOL}" | python -m json.tool

echo ""
echo "📋 Querying all finance domain features:"
curl -s "${BASE_URL}/api/features/finance" | python -m json.tool

echo ""
echo "📊 Feature registry information:"
curl -s "${BASE_URL}/api/registry/list" | python -m json.tool

echo ""
echo "🎯 Running sample backtest:"
curl -s -X POST "${BASE_URL}/api/backtest/run" \
     -H "Content-Type: application/json" \
     -d '{
       "symbol": "BTCUSDT",
       "initial_capital": 50000,
       "strategy": "moving_average_crossover"
     }' | python -m json.tool

echo ""
echo "✅ Finance demo completed!"
echo "💡 Next steps:"
echo "   - Visit http://localhost:8088/docs for interactive API"  
echo "   - Run IoT simulation: python ingestion/iot_device_simulator.py"
echo "   - Test RAG query: curl -X POST '${BASE_URL}/api/rag/query' -H 'Content-Type: application/json' -d '{\"query\":\"機器震動\"}'"