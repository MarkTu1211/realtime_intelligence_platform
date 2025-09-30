import time
from collections import defaultdict, deque
from typing import Dict, List, Any, Optional
import statistics
import math
from dataclasses import asdict
from hkpc_platform.core.registry_loader import FeatureDefinition
from hkpc_platform.core.envelope import Event
from hkpc_platform.core.config import WINDOW_SIZES
from hkpc_platform.core.metrics import feature_compute_latency, feature_cache_hits, feature_cache_misses
import re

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
    # Track last events (for quick recent events retrieval)
    # We'll just keep them in the same deque; retrieval method will slice.
    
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
                feature_cache_hits.inc()
                return self.feature_cache[cache_key]
        feature_cache_misses.inc()
        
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
            
            # Extract values based on aggregation function (parsing expression)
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
        """Apply aggregation expression.

        Supported:
          avg(field), sum(field), min(field), max(field), std(field)
          std(field)/avg(field)
          (last(field)-first(field))/first(field)
          count(), count_if(field <|>|<=|>=|== number)
        Fallback: avg of first recognized numeric field.
        """
        if not window_events:
            return None
        try:
            expr = agg_func.strip()
            if expr == "count()":
                return float(len(window_events))
            m = re.match(r"count_if\((\w+)\s*(==|<=|>=|<|>)\s*([-+]?[0-9]*\.?[0-9]+)\)", expr)
            if m:
                field, op, num = m.groups()
                threshold = float(num)
                cnt = 0
                for _, data in window_events:
                    if field in data and isinstance(data[field], (int,float)):
                        v = float(data[field])
                        if ((op=='<' and v<threshold) or (op=='>' and v>threshold) or
                            (op=='<=' and v<=threshold) or (op=='>=' and v>=threshold) or
                            (op=='==' and v==threshold)):
                            cnt += 1
                return float(cnt)
            vol = re.match(r"std\((\w+)\)/avg\((\w+)\)", expr)
            mom = re.match(r"\(last\((\w+)\)-first\((\w+)\)\)/first\((\w+)\)", expr)
            simple = re.match(r"(avg|sum|min|max|std)\((\w+)\)", expr)
            ema_pat = re.match(r"ema_(\d+)\((\w+)\)", expr)
            roll_sum_pat = re.match(r"rolling_sum_(\d+)\((\w+)\)", expr)
            def collect(f):
                vals = []
                for _, data in window_events:
                    if f in data and isinstance(data[f], (int,float)):
                        vals.append(float(data[f]))
                return vals
            if ema_pat:
                period = int(ema_pat.group(1)); field = ema_pat.group(2)
                vals = collect(field)
                if not vals: return None
                if period < 1: period = 1
                alpha = 2/(period+1)
                ema = vals[0]
                for v in vals[1:]:
                    ema = (v - ema)*alpha + ema
                return ema
            if roll_sum_pat:
                period = int(roll_sum_pat.group(1)); field = roll_sum_pat.group(2)
                vals = collect(field)
                if not vals: return None
                if period < 1: period = 1
                recent = vals[-period:]
                return float(sum(recent))
            if vol and vol.group(1)==vol.group(2):
                f = vol.group(1)
                vals = collect(f)
                if len(vals)<2:
                    return 0.0
                mean_v = statistics.mean(vals)
                return statistics.stdev(vals)/mean_v if mean_v!=0 else 0.0
            if mom and mom.group(1)==mom.group(2)==mom.group(3):
                f = mom.group(1)
                vals = collect(f)
                if len(vals)<2:
                    return 0.0
                return (vals[-1]-vals[0]) / vals[0] if vals[0]!=0 else 0.0
            if simple:
                func, f = simple.groups()
                vals = collect(f)
                if not vals:
                    return None
                if func=='avg': return statistics.mean(vals)
                if func=='sum': return sum(vals)
                if func=='min': return min(vals)
                if func=='max': return max(vals)
                if func=='std': return statistics.stdev(vals) if len(vals)>1 else 0.0
            fallback_fields = ['value','price','volume','temp_c','vibration_rms','active_power_kw','amount']
            vals=[]
            for _, data in window_events:
                for f in fallback_fields:
                    if f in data and isinstance(data[f], (int,float)):
                        vals.append(float(data[f])); break
            if not vals:
                return None
            return statistics.mean(vals)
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

    def get_recent_events(self, entity_id: str, limit: int = 20):
        """Return up to last N raw events (most recent first) for an entity."""
        if entity_id not in self.entity_events:
            return []
        # events stored oldest->newest; slice from end
        items = list(self.entity_events[entity_id])[-limit:]
        out = []
        for ts, data in reversed(items):
            out.append({
                "ts": int(ts*1000),
                "data": data
            })
        return out

    def reset_entity(self, entity_id: str):
        """Clear all events and cached features for one entity."""
        if entity_id in self.entity_events:
            del self.entity_events[entity_id]
        # remove cached features
        keys_to_remove = [k for k in self.feature_cache.keys() if k[0]==entity_id]
        for k in keys_to_remove:
            del self.feature_cache[k]
            if k in self.cache_timestamps:
                del self.cache_timestamps[k]
        return {"status":"reset","entity":entity_id}