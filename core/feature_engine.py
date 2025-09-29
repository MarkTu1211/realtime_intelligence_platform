import time
from collections import defaultdict, deque
import statistics
import math
from typing import Dict, List, Any, Optional
from .utils_time import parse_window_str, now_ms
from .envelope import Envelope

class SlidingWindowFeatureEngine:
    def __init__(self, feature_defs, max_window_sec=24*3600):
        self.feature_defs = feature_defs
        self.max_window_sec = max_window_sec
        
        # Storage: domain -> entity -> feature -> time-series data
        self.data = defaultdict(lambda: defaultdict(lambda: defaultdict(deque)))
        
        # Cache computed features temporarily
        self.feature_cache = defaultdict(dict)
        
    def add_event(self, envelope: Envelope):
        """Add event to sliding windows and trigger feature computation"""
        domain = envelope.domain
        entity = envelope.entity
        timestamp_ms = envelope.timestamp_ms
        
        # Store raw event data
        event_data = {
            'timestamp_ms': timestamp_ms,
            'data': envelope.data
        }
        
        # Add to all relevant feature windows for this domain/entity
        relevant_features = [f for f in self.feature_defs 
                           if f.domain == domain and f.entity == entity]
        
        for feature_def in relevant_features:
            feature_queue = self.data[domain][entity][feature_def.name]
            feature_queue.append(event_data)
            
            # Clean old data beyond window
            window_sec = parse_window_str(feature_def.window)
            cutoff_ms = timestamp_ms - (window_sec * 1000)
            
            while feature_queue and feature_queue[0]['timestamp_ms'] < cutoff_ms:
                feature_queue.popleft()
    
    def compute_features(self, domain: str, entity: str) -> Dict[str, Any]:
        """Compute current feature values for given domain/entity"""
        features = {}
        current_time = now_ms()
        
        relevant_defs = [f for f in self.feature_defs 
                        if f.domain == domain and f.entity == entity]
        
        for feature_def in relevant_defs:
            try:
                feature_queue = self.data[domain][entity][feature_def.name]
                if not feature_queue:
                    features[feature_def.name] = None
                    continue
                
                # Extract values based on aggregation function
                values = []
                for event in feature_queue:
                    # Simple extraction - in real system would parse data fields
                    if 'value' in event['data']:
                        values.append(float(event['data']['value']))
                    elif 'price' in event['data']:
                        values.append(float(event['data']['price']))
                    elif 'temp_c' in event['data']:
                        values.append(float(event['data']['temp_c']))
                    elif 'vibration_rms' in event['data']:
                        values.append(float(event['data']['vibration_rms']))
                
                if not values:
                    features[feature_def.name] = None
                    continue
                
                # Compute aggregation
                result = self._compute_aggregation(feature_def.agg, values)
                features[feature_def.name] = result
                
            except Exception as e:
                print(f"Error computing feature {feature_def.name}: {e}")
                features[feature_def.name] = None
        
        # Add some anomaly flags
        features['anomaly_count_1h'] = self._count_anomalies(domain, entity)
        
        return features
    
    def _compute_aggregation(self, agg_func: str, values: List[float]) -> Optional[float]:
        """Compute aggregation function on values"""
        if not values:
            return None
            
        try:
            if agg_func.startswith('std('):
                return statistics.stdev(values) if len(values) > 1 else 0.0
            elif agg_func.startswith('avg(') or agg_func.startswith('mean('):
                return statistics.mean(values)
            elif 'std(' in agg_func and 'avg(' in agg_func:
                # volatility-like calculation
                if len(values) > 1:
                    return statistics.stdev(values) / statistics.mean(values) if statistics.mean(values) != 0 else 0.0
                return 0.0
            elif '(last(' in agg_func and 'first(' in agg_func:
                # rate calculation
                return (values[-1] - values[0]) / len(values) if len(values) > 1 else 0.0
            elif agg_func == 'last':
                return values[-1]
            elif agg_func == 'first':
                return values[0]
            elif agg_func == 'max':
                return max(values)
            elif agg_func == 'min':
                return min(values)
            elif agg_func == 'sum':
                return sum(values)
            else:
                # Default to average
                return statistics.mean(values)
        except Exception as e:
            print(f"Error in aggregation {agg_func}: {e}")
            return None
    
    def _count_anomalies(self, domain: str, entity: str) -> int:
        """Count anomalies in the last hour (placeholder logic)"""
        # Simple placeholder: count events with high values
        count = 0
        current_time = now_ms()
        cutoff_ms = current_time - (3600 * 1000)  # 1 hour
        
        for feature_name, feature_queue in self.data[domain][entity].items():
            for event in feature_queue:
                if event['timestamp_ms'] >= cutoff_ms:
                    if 'value' in event['data'] and float(event['data']['value']) > 100:
                        count += 1
                    elif 'temp_c' in event['data'] and float(event['data']['temp_c']) > 80:
                        count += 1
        
        return count