from typing import Dict, List, Any
import random
import time

def simulate_maintenance(equipment_data: List[Dict], vib_col="vibration_rms", threshold=6.0, advance_minutes=30):
    """
    Synthetic maintenance simulation:
    - If vibration exceeds threshold we assume a failure in next X minutes
    - Returns maintenance recommendations and predicted failure times
    
    Args:
        equipment_data: List of equipment readings
        vib_col: Column name for vibration data
        threshold: Vibration threshold for maintenance alert
        advance_minutes: Minutes of advance warning
    
    Returns:
        Dictionary with maintenance recommendations
    """
    
    maintenance_alerts = []
    failure_predictions = []
    
    for i, data_point in enumerate(equipment_data):
        if vib_col not in data_point:
            continue
            
        vibration = float(data_point[vib_col])
        timestamp = data_point.get("timestamp", time.time())
        device_id = data_point.get("device_id", f"device_{i}")
        
        # Simple threshold-based maintenance logic
        if vibration > threshold:
            # Predict failure time based on vibration severity
            severity_factor = min(vibration / threshold, 3.0)  # cap at 3x threshold
            predicted_failure_minutes = max(advance_minutes / severity_factor, 5)  # min 5 minutes
            
            failure_time = timestamp + (predicted_failure_minutes * 60)
            
            alert = {
                "device_id": device_id,
                "alert_type": "HIGH_VIBRATION",
                "current_vibration": round(vibration, 2),
                "threshold": threshold,
                "severity": "CRITICAL" if vibration > threshold * 2 else "WARNING",
                "predicted_failure_time": failure_time,
                "advance_warning_minutes": round(predicted_failure_minutes, 1),
                "recommended_action": "IMMEDIATE_INSPECTION" if vibration > threshold * 2 else "SCHEDULE_MAINTENANCE"
            }
            
            maintenance_alerts.append(alert)
            
            failure_predictions.append({
                "device_id": device_id,
                "failure_probability": min(0.9, (vibration / threshold) * 0.3),
                "estimated_failure_time": failure_time,
                "confidence": random.uniform(0.7, 0.95)  # simulated confidence
            })
    
    # Calculate overall fleet health
    total_devices = len(set(d.get("device_id", f"device_{i}") for i, d in enumerate(equipment_data)))
    critical_devices = len([a for a in maintenance_alerts if a["severity"] == "CRITICAL"])
    
    fleet_health_score = max(0, (total_devices - critical_devices) / total_devices) if total_devices > 0 else 1.0
    
    return {
        "maintenance_alerts": maintenance_alerts,
        "failure_predictions": failure_predictions,
        "fleet_health_score": round(fleet_health_score, 3),
        "total_devices_monitored": total_devices,
        "critical_alerts": critical_devices,
        "simulation_timestamp": time.time()
    }

class MaintenanceSimAdapter:
    """Adapter class for maintenance simulation integration"""
    
    def __init__(self, vibration_threshold=6.0, temp_threshold=80.0):
        self.vib_threshold = vibration_threshold
        self.temp_threshold = temp_threshold
        self.maintenance_history = []
    
    def process_equipment_batch(self, batch_data: List[Dict]) -> Dict[str, Any]:
        """Process a batch of equipment readings and return maintenance insights"""
        
        # Separate vibration and temperature data
        vib_data = [d for d in batch_data if "vibration_rms" in d]
        temp_data = [d for d in batch_data if "temp_c" in d]
        
        results = {
            "vibration_analysis": {},
            "temperature_analysis": {},
            "combined_risk_score": 0.0
        }
        
        # Analyze vibration data
        if vib_data:
            vib_results = simulate_maintenance(vib_data, "vibration_rms", self.vib_threshold)
            results["vibration_analysis"] = vib_results
        
        # Analyze temperature data (simplified)
        if temp_data:
            temp_alerts = []
            for data_point in temp_data:
                temp = float(data_point["temp_c"])
                if temp > self.temp_threshold:
                    temp_alerts.append({
                        "device_id": data_point.get("device_id", "unknown"),
                        "alert_type": "HIGH_TEMPERATURE",
                        "current_temp": temp,
                        "threshold": self.temp_threshold,
                        "recommended_action": "CHECK_COOLING_SYSTEM"
                    })
            
            results["temperature_analysis"] = {
                "temperature_alerts": temp_alerts,
                "avg_temperature": sum(float(d["temp_c"]) for d in temp_data) / len(temp_data)
            }
        
        # Calculate combined risk score
        vib_risk = len(results.get("vibration_analysis", {}).get("maintenance_alerts", []))
        temp_risk = len(results.get("temperature_analysis", {}).get("temperature_alerts", []))
        total_devices = len(set(d.get("device_id", f"dev_{i}") for i, d in enumerate(batch_data)))
        
        results["combined_risk_score"] = (vib_risk + temp_risk) / max(total_devices, 1)
        
        return results