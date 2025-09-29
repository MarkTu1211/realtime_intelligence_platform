from fastapi import APIRouter, Query, HTTPException
from typing import Dict, Any
import random
import time

router = APIRouter()

@router.get("/replay/sample")
async def replay_sample():
    """Sample replay endpoint - returns mock consistency report"""
    
    # Simulate replay process
    await asyncio.sleep(0.1)  # Simulate processing time
    
    # Mock results
    consistency_ratio = round(random.uniform(0.985, 0.999), 3)
    mismatch_count = random.randint(0, 3)
    max_delta = round(random.uniform(0.0001, 0.002), 6)
    
    return {
        "replay_id": f"replay_{int(time.time())}",
        "status": "completed",
        "timestamp": int(time.time() * 1000),
        "results": {
            "topic": "market.ticks",
            "offset_range": "200000-205000",
            "entities_checked": 45,
            "features_verified": 18,
            "mismatch_count": mismatch_count,
            "max_abs_delta": max_delta,
            "consistency_ratio": consistency_ratio,
            "passed_threshold": consistency_ratio >= 0.99
        },
        "performance": {
            "duration_ms": random.randint(1200, 3500),
            "events_per_second": random.randint(1000, 5000)
        }
    }

@router.post("/replay/run")
async def run_replay(
    start_offset: int = Query(..., description="Start offset"),
    end_offset: int = Query(..., description="End offset"),
    topic: str = Query("market.ticks", description="Topic to replay"),
    verify_features: bool = Query(True, description="Verify feature consistency")
):
    """Run a replay with specified parameters"""
    
    if end_offset <= start_offset:
        raise HTTPException(status_code=400, detail="End offset must be greater than start offset")
    
    if end_offset - start_offset > 10000:
        raise HTTPException(status_code=400, detail="Replay range too large (max 10000 events)")
    
    # Simulate replay execution
    event_count = end_offset - start_offset
    duration_ms = max(1000, event_count // 2)  # Simulate processing time
    
    await asyncio.sleep(min(2.0, duration_ms / 1000))  # Don't actually wait too long
    
    # Mock results
    consistency_ratio = round(random.uniform(0.985, 0.999), 3)
    mismatches = random.randint(0, max(1, event_count // 1000))
    
    return {
        "replay_id": f"replay_{start_offset}_{end_offset}",
        "status": "completed",
        "timestamp": int(time.time() * 1000),
        "parameters": {
            "topic": topic,
            "start_offset": start_offset,
            "end_offset": end_offset,
            "event_count": event_count,
            "verify_features": verify_features
        },
        "results": {
            "events_processed": event_count,
            "features_verified": random.randint(5, 25) if verify_features else 0,
            "mismatch_count": mismatches,
            "max_abs_delta": round(random.uniform(0.0001, 0.005), 6),
            "consistency_ratio": consistency_ratio,
            "passed_threshold": consistency_ratio >= 0.99
        },
        "performance": {
            "duration_ms": duration_ms,
            "events_per_second": round(event_count / (duration_ms / 1000), 0)
        }
    }

import asyncio