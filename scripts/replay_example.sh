#!/usr/bin/env bash
set -e

echo "🔄 [Replay Demo] Testing replay consistency..."

BASE_URL="http://localhost:8088"

# Check API connectivity
curl -s -f "${BASE_URL}/health" > /dev/null || {
    echo "❌ API not running!"
    exit 1
}

echo "📊 Running sample replay consistency check:"
curl -s "${BASE_URL}/api/replay/sample" | python -m json.tool

echo ""
echo "🚀 Initiating replay for finance domain:"
START_TS=$(python -c "import time; print(int((time.time() - 3600) * 1000))")  # 1 hour ago
END_TS=$(python -c "import time; print(int(time.time() * 1000))")             # now

curl -s -X POST "${BASE_URL}/api/replay/run?domain=finance&entity=BTCUSDT&start_timestamp=${START_TS}&end_timestamp=${END_TS}&replay_speed=10.0" | python -m json.tool

echo ""
echo "✅ Replay demo completed!"