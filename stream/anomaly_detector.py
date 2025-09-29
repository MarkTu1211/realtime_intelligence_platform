import statistics
from typing import List, Dict, Any, Optional
from collections import deque

class SimpleAnomalyDetector:
    def __init__(self, threshold_z=3.0, min_points=8):
        self.threshold = threshold_z
        self.min_points = min_points
        self.history = defaultdict(deque)  # entity -> historical values
    
    def detect_anomaly(self, entity: str, value: float, window_size: int = 50) -> Dict[str, Any]:
        """
        Simple Z-score based anomaly detection
        Returns: {is_anomaly: bool, z_score: float, confidence: float}
        """
        entity_history = self.history[entity]
        entity_history.append(value)
        
        # Keep only recent history
        if len(entity_history) > window_size:
            entity_history.popleft()
        
        if len(entity_history) < self.min_points:
            return {
                "is_anomaly": False,
                "z_score": 0.0,
                "confidence": 0.0,
                "reason": "insufficient_data"
            }
        
        # Calculate Z-score
        values = list(entity_history)
        mean_val = statistics.mean(values)
        std_val = statistics.stdev(values) if len(values) > 1 else 0.0
        
        if std_val == 0:
            z_score = 0.0
        else:
            z_score = (value - mean_val) / std_val
        
        is_anomaly = abs(z_score) > self.threshold
        confidence = min(abs(z_score) / self.threshold, 1.0) if self.threshold > 0 else 0.0
        
        result = {
            "is_anomaly": is_anomaly,
            "z_score": round(z_score, 3),
            "confidence": round(confidence, 3),
            "mean": round(mean_val, 3),
            "std": round(std_val, 3)
        }
        
        if is_anomaly:
            if z_score > self.threshold:
                result["anomaly_type"] = "high_value"
            else:
                result["anomaly_type"] = "low_value"
        
        return result

# Import fix
from collections import defaultdict