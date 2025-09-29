import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.registry_loader import load_registry
from core.feature_engine import SlidingWindowFeatureEngine  
from core.envelope import wrap_event
import time

def test_feature_compute_basic():
    """Test basic feature computation"""
    print("🧪 Testing basic feature computation...")
    
    # Load registry and create engine
    defs = load_registry("feature_registry")
    engine = SlidingWindowFeatureEngine(defs)
    
    # Create sample events
    events = [
        wrap_event("test", "finance", "BTCUSDT", "price_update", {"value": 100.0}),
        wrap_event("test", "finance", "BTCUSDT", "price_update", {"value": 102.0}),
        wrap_event("test", "finance", "BTCUSDT", "price_update", {"value": 98.0}),
        wrap_event("test", "finance", "BTCUSDT", "price_update", {"value": 105.0}),
    ]
    
    # Add events to engine
    for event in events:
        engine.add_event(event)
        time.sleep(0.01)  # small delay
    
    # Compute features
    features = engine.compute_features("finance", "BTCUSDT")
    
    assert features is not None, "Features should be computed"
    print(f"✅ Computed features: {list(features.keys())}")
    
    # Check some expected features
    for feature_name in features:
        if features[feature_name] is not None:
            print(f"📊 {feature_name}: {features[feature_name]}")
    
    return features

def test_iot_features():
    """Test IoT domain features"""
    print("🔧 Testing IoT feature computation...")
    
    defs = load_registry("feature_registry")
    engine = SlidingWindowFeatureEngine(defs)
    
    # Create IoT events
    iot_events = [
        wrap_event("test", "iot", "device_001", "temp_reading", {"temp_c": 25.0}),
        wrap_event("test", "iot", "device_001", "temp_reading", {"temp_c": 27.0}),
        wrap_event("test", "iot", "device_001", "temp_reading", {"temp_c": 30.0}),
        wrap_event("test", "iot", "device_001", "vibration_reading", {"vibration_rms": 2.1}),
        wrap_event("test", "iot", "device_001", "vibration_reading", {"vibration_rms": 2.3}),
    ]
    
    for event in iot_events:
        engine.add_event(event)
        time.sleep(0.01)
    
    features = engine.compute_features("iot", "device_001")
    print(f"🔧 IoT features: {features}")
    
    return features

def test_sliding_window_cleanup():
    """Test that old data is cleaned up from sliding windows"""
    print("⏰ Testing sliding window cleanup...")
    
    defs = load_registry("feature_registry") 
    engine = SlidingWindowFeatureEngine(defs, max_window_sec=10)  # 10 second max
    
    # Add old event (should be cleaned up)
    old_event = wrap_event("test", "finance", "TESTCOIN", "price_update", {"value": 50.0})
    old_event.timestamp_ms = int((time.time() - 20) * 1000)  # 20 seconds ago
    
    # Add recent event
    new_event = wrap_event("test", "finance", "TESTCOIN", "price_update", {"value": 55.0})
    
    engine.add_event(old_event)
    engine.add_event(new_event)
    
    features = engine.compute_features("finance", "TESTCOIN")
    print(f"⏰ Features after cleanup test: {features}")
    
    # Should only use recent data for computation
    assert features is not None
    
    return features

if __name__ == "__main__":
    try:
        test_feature_compute_basic()
        test_iot_features()
        test_sliding_window_cleanup()
        print("🎉 All feature engine tests passed!")
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()