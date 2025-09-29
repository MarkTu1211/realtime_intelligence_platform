import statistics
import math
from typing import List, Dict, Any, Optional
from collections import deque

class SimpleAnomalyDetector:
    """Simple statistical anomaly detection"""
    
    def __init__(self, threshold_z: float = 3.0, min_points: int = 8):
        self.threshold = threshold_z
        self.min_points = min_points
        
        # Store recent values for each entity/field combination
        self.value_buffers: Dict[str, deque] = {}
    
    def add_value(self, entity_id: str, field: str, value: float) -> bool:
        """Add value and return True if anomalous"""
        key = f"{entity_id}:{field}"
        
        if key not in self.value_buffers:
            self.value_buffers[key] = deque(maxlen=100)  # Keep last 100 values
        
        buffer = self.value_buffers[key]
        buffer.append(value)
        
        # Need minimum points for statistics
        if len(buffer) < self.min_points:
            return False
        
        try:
            mean = statistics.mean(buffer)
            stdev = statistics.stdev(buffer)
            
            if stdev == 0:
                return False
                
            z_score = abs((value - mean) / stdev)
            return z_score > self.threshold
            
        except Exception:
            return False
    
    def detect_price_spike(self, prices: List[float]) -> Dict[str, Any]:
        """Detect price spikes using bi-power variation"""
        if len(prices) < 3:
            return {"is_spike": False, "z_score": 0.0}
        
        try:
            # Calculate returns
            returns = [prices[i] / prices[i-1] - 1 for i in range(1, len(prices))]
            
            # Z-score of latest return
            if len(returns) >= 2:
                mean_return = statistics.mean(returns[:-1])
                std_return = statistics.stdev(returns[:-1]) if len(returns) > 2 else 0.1
                
                latest_return = returns[-1]
                z_score = abs((latest_return - mean_return) / std_return) if std_return > 0 else 0
                
                return {
                    "is_spike": z_score > self.threshold,
                    "z_score": round(z_score, 2),
                    "latest_return": round(latest_return * 100, 2)  # As percentage
                }
        except Exception as e:
            print(f"Error in spike detection: {e}")
            
        return {"is_spike": False, "z_score": 0.0}
    
    def detect_volume_surge(self, volumes: List[float]) -> Dict[str, Any]:
        """Detect volume surges"""
        if len(volumes) < self.min_points:
            return {"is_surge": False, "ratio": 1.0}
        
        try:
            recent_avg = statistics.mean(volumes[-3:])  # Last 3 values
            baseline_avg = statistics.mean(volumes[:-3])  # Earlier values
            
            if baseline_avg > 0:
                ratio = recent_avg / baseline_avg
                is_surge = ratio > 2.0  # 2x increase
                
                return {
                    "is_surge": is_surge,
                    "ratio": round(ratio, 2)
                }
        except Exception:
            pass
            
        return {"is_surge": False, "ratio": 1.0}
    
    def detect_device_anomaly(self, temp: float, vibration: float, power: float, entity_id: str) -> Dict[str, Any]:
        """Detect device anomalies across multiple sensors"""
        anomalies = {}
        
        # Check each sensor
        temp_anomaly = self.add_value(entity_id, "temp", temp)
        vib_anomaly = self.add_value(entity_id, "vibration", vibration) 
        power_anomaly = self.add_value(entity_id, "power", power)
        
        # Combined anomaly score
        anomaly_count = sum([temp_anomaly, vib_anomaly, power_anomaly])
        
        return {
            "temp_anomaly": temp_anomaly,
            "vibration_anomaly": vib_anomaly,
            "power_anomaly": power_anomaly,
            "anomaly_count": anomaly_count,
            "is_critical": anomaly_count >= 2  # 2+ sensors anomalous
        }
    
    def get_stats(self) -> Dict[str, int]:
        """Get detector statistics"""
        return {
            "tracked_series": len(self.value_buffers),
            "total_points": sum(len(buf) for buf in self.value_buffers.values())
        }