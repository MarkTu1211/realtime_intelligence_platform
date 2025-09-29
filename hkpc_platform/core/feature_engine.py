import time
from collections import defaultdict, deque
from typing import Dict, List, Any, Optional
import statistics
import math
from dataclasses import asdict
from core.registry_loader import FeatureDefinition
from core.envelope import Event
from core.config import WINDOW_SIZES
from core.metrics import feature_compute_latency

class SlidingWindowFeatureEngine:
    """
    In-memory sliding window feature computation engine
    """
    
    def __init__(self, feature_defs: List[FeatureDefinition], max_window_sec: int = 24*3600):
        self.feature_defs = feature_defs
        self.max_window_sec = max_window_sec
        
        # Store events for each entity: entity_id -> deque of (timestamp, data)
        self.entity_events = defaultdict(lambda: deque())
        
        # Cache computed features: (entity_id, feature_name) -> value
        self.feature_cache = {}
        self.cache_timestamps = {}
        
        print(f"Initialized FeatureEngine with {len(feature_defs)} features")
    
    def add_event(self, event: Event):
        """Add new event to sliding windows"""
        entity_id = event.context.entity_id
        timestamp = event.envelope.ingest_ts / 1000.0  # Convert to seconds
        
        # Add to sliding window
        self.entity_events[entity_id].append((timestamp, event.data))
        
        # Clean old events beyond max window
        cutoff_time = timestamp - self.max_window_sec
        while (self.entity_events[entity_id] and 
               self.entity_events[entity_id][0][0] < cutoff_time):
            self.entity_events[entity_id].popleft()
        
        # Invalidate cached features for this entity
        self._invalidate_cache(entity_id)
    
    def get_features(self, entity_id: str, domain: str = None) -> Dict[str, Any]:
        """Get all computed features for an entity"""
        features = {}
        
        for feature_def in self.feature_defs:
            if domain and feature_def.domain != domain:
                continue
                
            if feature_def.entity != "symbol" and feature_def.entity != "device" and feature_def.entity != "robot" and feature_def.entity != "meter" and feature_def.entity != "user":
                # For now, accept any entity type
                pass
                
            value = self._compute_feature(entity_id, feature_def)
            if value is not None:
                features[feature_def.name] = value
        
        return features
    
    def _compute_feature(self, entity_id: str, feature_def: FeatureDefinition) -> Optional[float]:
        """Compute a single feature value"""
        cache_key = (entity_id, feature_def.name)
        
        # Check cache
        if cache_key in self.feature_cache:
            cache_time = self.cache_timestamps.get(cache_key, 0)
            if time.time() - cache_time < 10:  # Cache for 10 seconds
                return self.feature_cache[cache_key]
        
        start_time = time.time()
        
        try:
            # Get window size
            window_seconds = WINDOW_SIZES.get(feature_def.window, 300)  # Default 5m
            
            # Get events in window
            now = time.time()
            cutoff = now - window_seconds
            
            window_events = [
                (ts, data) for ts, data in self.entity_events[entity_id]
                if ts >= cutoff
            ]
            
            if not window_events:
                return None
            
            # Extract values based on aggregation function
            value = self._apply_aggregation(window_events, feature_def.agg)
            
            # Cache result
            self.feature_cache[cache_key] = value
            self.cache_timestamps[cache_key] = time.time()
            
            # Record metrics
            latency_ms = (time.time() - start_time) * 1000
            feature_compute_latency.observe(latency_ms)
            
            return value
            
        except Exception as e:
            print(f"Error computing feature {feature_def.name}: {e}")
            return None
    
    def _apply_aggregation(self, window_events: List[tuple], agg_func: str) -> Optional[float]:
        """Apply aggregation function to window events"""
        if not window_events:
            return None
            
        try:
            if agg_func == "count()":
                return float(len(window_events))
            
            # Extract numeric values (assuming 'value', 'price', 'temp_c', 'vibration_rms', etc.)
            values = []
            for _, data in window_events:
                # Try common field names
                for field in ['value', 'price', 'temp_c', 'vibration_rms', 'active_power_kw', 'amount']:
                    if field in data and isinstance(data[field], (int, float)):
                        values.append(float(data[field]))
                        break
            
            if not values:
                return None
            
            # Apply aggregation
            if agg_func.startswith("avg(") or agg_func == "mean":
                return statistics.mean(values)
            elif agg_func.startswith("sum("):
                return sum(values)
            elif agg_func.startswith("std(") or agg_func.startswith("std(price)/avg(price)"):
                if len(values) < 2:
                    return 0.0
                if "avg" in agg_func:  # volatility calculation
                    mean_val = statistics.mean(values)
                    return statistics.stdev(values) / mean_val if mean_val != 0 else 0.0
                return statistics.stdev(values)
            elif agg_func.startswith("min("):
                return min(values)
            elif agg_func.startswith("max("):
                return max(values)
            elif "last" in agg_func and "first" in agg_func:  # rate calculations
                if len(values) >= 2:
                    return (values[-1] - values[0]) / (len(window_events) * 60 / len(values))  # per minute
                return 0.0
            else:
                # Default to mean
                return statistics.mean(values)
                
        except Exception as e:
            print(f"Error in aggregation {agg_func}: {e}")
            return None
    
    def _invalidate_cache(self, entity_id: str):
        """Invalidate cached features for entity"""
        keys_to_remove = [k for k in self.feature_cache.keys() if k[0] == entity_id]
        for key in keys_to_remove:
            del self.feature_cache[key]
            if key in self.cache_timestamps:
                del self.cache_timestamps[key]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get engine statistics"""
        total_events = sum(len(events) for events in self.entity_events.values())
        return {
            "total_entities": len(self.entity_events),
            "total_events": total_events,
            "cached_features": len(self.feature_cache),
            "feature_definitions": len(self.feature_defs)
        }