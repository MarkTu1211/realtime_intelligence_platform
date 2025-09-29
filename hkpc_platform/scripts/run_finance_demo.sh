#!/usr/bin/env bash
set -e

echo "[HKPC Finance Demo] Starting finance mode demonstration..."

# Check if API is running
if ! curl -s http://localhost:8088/health > /dev/null; then
    echo "Error: API server not running. Please start with: python api/api_gateway.py"
    exit 1
fi

echo "[1/5] Sending finance mock events (BTCUSDT)..."
for i in $(seq 1 10); do
    VAL=$(python -c "import random; print(f'{100 + random.random() * 2:.2f}')")
    echo "  Sending price: $VAL"
    curl -s -X POST "http://localhost:8088/api/ingest/simple?domain=finance&entity=BTCUSDT&value=${VAL}&field=price" > /dev/null
    sleep 0.5
done

echo ""
echo "[2/5] Sending volume data..."
for i in $(seq 1 5); do
    VOL=$(python -c "import random; print(f'{random.uniform(10, 50):.1f}')")
    echo "  Sending volume: $VOL"
    curl -s -X POST "http://localhost:8088/api/ingest/simple?domain=finance&entity=BTCUSDT&value=${VOL}&field=volume" > /dev/null
    sleep 0.3
done

echo ""
echo "[3/5] Waiting for feature computation..."
sleep 2

echo ""
echo "[4/5] Querying computed features..."
echo "=== BTCUSDT Features ==="
curl -s "http://localhost:8088/api/features/finance/BTCUSDT" | python -m json.tool

echo ""
echo "[5/5] Testing RAG query..."
echo "=== RAG Query Result ==="
curl -s "http://localhost:8088/api/rag/query?q=股價異常波動點樣處理&domain=finance" | python -m json.tool

echo ""
echo "[Demo Complete] Finance mode demonstration finished!"
echo "You can also try:"
echo "  - IoT simulation: python ingestion/iot_device_simulator.py"
echo "  - More RAG queries: curl 'http://localhost:8088/api/rag/query?q=YOUR_QUERY'"
echo "  - Replay test: curl 'http://localhost:8088/api/replay/sample'"