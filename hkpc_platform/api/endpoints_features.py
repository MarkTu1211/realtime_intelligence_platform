from fastapi import APIRouter, Query, HTTPException
from typing import Optional, Dict, Any
import time

router = APIRouter()

# Global feature engine instance (will be initialized in main)
feature_engine = None

def init_features_router(engine):
    """Initialize router with feature engine instance"""
    global feature_engine
    feature_engine = engine

@router.get("/features/{domain}/{entity_id}")
async def get_features(
    domain: str,
    entity_id: str,
    feature_names: Optional[str] = Query(None, description="Comma-separated feature names")
):
    """Get computed features for an entity"""
    if not feature_engine:
        raise HTTPException(status_code=500, detail="Feature engine not initialized")
    
    start_time = time.time()
    
    try:
        # Get all features for entity in domain
        features = feature_engine.get_features(entity_id, domain)
        
        # Filter by requested feature names if provided
        if feature_names:
            requested = set(feature_names.split(','))
            features = {k: v for k, v in features.items() if k in requested}
        
        latency_ms = (time.time() - start_time) * 1000
        
        return {
            "entity_id": entity_id,
            "domain": domain,
            "features": features,
            "timestamp": int(time.time() * 1000),
            "latency_ms": round(latency_ms, 2),
            "feature_count": len(features)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting features: {str(e)}")

@router.get("/features/{domain}")
async def get_domain_features(domain: str, limit: int = Query(10, ge=1, le=100)):
    """Get features for all entities in a domain (limited)"""
    if not feature_engine:
        raise HTTPException(status_code=500, detail="Feature engine not initialized")
    
    # This is a simplified implementation
    # In a real system, you'd track active entities per domain
    return {
        "domain": domain,
        "message": f"Domain features endpoint - would return features for up to {limit} entities",
        "available_domains": ["finance", "iot", "robotics", "energy", "security"]
    }

@router.get("/features/stats")
async def get_feature_stats():
    """Get feature engine statistics"""
    if not feature_engine:
        raise HTTPException(status_code=500, detail="Feature engine not initialized")
    
    stats = feature_engine.get_stats()
    
    return {
        "engine_stats": stats,
        "timestamp": int(time.time() * 1000)
    }

@router.post("/ingest/simple")
async def simple_ingest(
    domain: str = Query(..., description="Event domain"),
    entity: str = Query(..., description="Entity ID"), 
    value: float = Query(..., description="Numeric value"),
    field: str = Query("value", description="Field name")
):
    """Simple ingestion endpoint for testing"""
    if not feature_engine:
        raise HTTPException(status_code=500, detail="Feature engine not initialized")
    
    from core.envelope import wrap_event
    
    # Create a simple event
    event_data = {
        field: value,
        "timestamp": int(time.time() * 1000)
    }
    
    event = wrap_event(
        source="api_ingest",
        domain=domain,
        entity_type="symbol" if domain == "finance" else "device",
        entity_id=entity,
        data=event_data
    )
    
    # Add to feature engine
    feature_engine.add_event(event)
    
    return {
        "status": "ingested",
        "entity": entity,
        "domain": domain,
        "value": value,
        "trace_id": event.envelope.trace_id
    }