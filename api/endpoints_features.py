from fastapi import APIRouter, Query, HTTPException
import time
from typing import Dict, List, Any
from core.feature_engine import SlidingWindowFeatureEngine
from core.registry_loader import load_registry
from core.envelope import wrap_event
from core.metrics import MetricsCollector

router = APIRouter()

# Global feature engine instance
FEATURE_ENGINE = None
REGISTRY = []

def get_feature_engine():
    """Get or initialize feature engine"""
    global FEATURE_ENGINE, REGISTRY
    if FEATURE_ENGINE is None:
        REGISTRY = load_registry("feature_registry")
        FEATURE_ENGINE = SlidingWindowFeatureEngine(REGISTRY)
    return FEATURE_ENGINE

@router.get("/features/{domain}/{entity}")
async def get_features(domain: str, entity: str):
    """Get computed features for a specific domain/entity"""
    try:
        engine = get_feature_engine()
        start_time = time.time()
        
        features = engine.compute_features(domain, entity)
        
        # Record metrics
        compute_time_ms = (time.time() - start_time) * 1000
        MetricsCollector.record_feature_compute_time(compute_time_ms)
        
        return {
            "domain": domain,
            "entity": entity,
            "features": features,
            "timestamp": int(time.time() * 1000),
            "compute_time_ms": round(compute_time_ms, 2)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error computing features: {str(e)}")

@router.get("/features/{domain}")
async def get_domain_features(domain: str):
    """Get all features for a domain"""
    engine = get_feature_engine()
    
    # Get all entities for this domain from the engine's data
    domain_data = engine.data.get(domain, {})
    entities = list(domain_data.keys())
    
    if not entities:
        return {
            "domain": domain,
            "entities": [],
            "message": "No data found for this domain"
        }
    
    results = {}
    for entity in entities:
        try:
            features = engine.compute_features(domain, entity)
            results[entity] = features
        except Exception as e:
            results[entity] = {"error": str(e)}
    
    return {
        "domain": domain,
        "entities": entities,
        "features": results,
        "timestamp": int(time.time() * 1000)
    }

@router.post("/ingest/simple")
async def ingest_simple_event(
    domain: str = Query(..., description="Domain (finance, iot, etc.)"),
    entity: str = Query(..., description="Entity identifier"), 
    value: float = Query(..., description="Numeric value"),
    event_type: str = Query("data_point", description="Event type")
):
    """Simple event ingestion endpoint for testing"""
    try:
        engine = get_feature_engine()
        
        # Create envelope
        event = wrap_event(
            source="api_ingest",
            domain=domain,
            entity=entity,
            event_type=event_type,
            data={"value": value}
        )
        
        # Add to feature engine
        engine.add_event(event)
        
        # Record metrics
        MetricsCollector.increment_ingest_events(domain, entity)
        
        return {
            "status": "success",
            "event_id": event.envelope_id,
            "domain": domain,
            "entity": entity,
            "value": value,
            "timestamp": event.timestamp_ms
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ingestion error: {str(e)}")

@router.get("/registry/list")
async def list_feature_registry():
    """List all feature definitions in the registry"""
    try:
        registry = load_registry("feature_registry")
        
        features_by_domain = {}
        for feature_def in registry:
            domain = feature_def.domain
            if domain not in features_by_domain:
                features_by_domain[domain] = []
            
            features_by_domain[domain].append({
                "name": feature_def.name,
                "entity": feature_def.entity,
                "window": feature_def.window,
                "agg": feature_def.agg,
                "description": getattr(feature_def, 'description', '')
            })
        
        return {
            "total_features": len(registry),
            "domains": list(features_by_domain.keys()),
            "features_by_domain": features_by_domain
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Registry error: {str(e)}")

@router.get("/health/features")
async def feature_health():
    """Feature engine health check"""
    engine = get_feature_engine()
    
    # Count active entities across domains
    domain_stats = {}
    total_entities = 0
    
    for domain, entities in engine.data.items():
        entity_count = len(entities)
        domain_stats[domain] = entity_count
        total_entities += entity_count
    
    return {
        "status": "healthy",
        "total_entities": total_entities,
        "domains": domain_stats,
        "feature_definitions": len(REGISTRY),
        "timestamp": int(time.time() * 1000)
    }