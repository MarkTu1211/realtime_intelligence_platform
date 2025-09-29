#!/usr/bin/env bash
set -e

echo "[HKPC Replay Demo] Testing replay functionality..."

echo "[1/3] Running sample replay..."
echo "=== Sample Replay Result ==="
curl -s "http://localhost:8088/api/replay/sample" | python -m json.tool

echo ""
echo "[2/3] Running custom replay with parameters..."
echo "=== Custom Replay Result ==="
curl -s "http://localhost:8088/api/replay/run?start_offset=1000&end_offset=1500&topic=market.ticks&verify_features=true" | python -m json.tool

echo ""
echo "[3/3] Checking feature engine stats..."
echo "=== Feature Engine Statistics ==="
curl -s "http://localhost:8088/api/features/stats" | python -m json.tool

echo ""
echo "[Replay Demo Complete] All replay tests finished!"