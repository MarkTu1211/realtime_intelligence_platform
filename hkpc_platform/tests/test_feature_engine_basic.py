from hkpc_platform.core.registry_loader import load_registry
from hkpc_platform.core.feature_engine import SlidingWindowFeatureEngine
from hkpc_platform.core.envelope import wrap_event
import time

def test_feature_compute_basic():
    """Test basic feature computation"""
    defs = load_registry("feature_registry")
    engine = SlidingWindowFeatureEngine(defs)
    
    # Test finance features
    for i in range(5):
        event = wrap_event(
            source="test",
            domain="finance", 
            entity_type="symbol",
            entity_id="TESTCOIN",
            data={"price": 100.0 + i, "volume": 10.0 + i}
        )
        engine.add_event(event)
        time.sleep(0.1)  # Small delay to create time series
    
    features = engine.get_features("TESTCOIN", "finance")
    assert len(features) > 0, "Should compute some features"
    
    # Check that we get numeric values
    for name, value in features.items():
        assert isinstance(value, (int, float)), f"Feature {name} should be numeric, got {type(value)}"
        assert value is not None, f"Feature {name} should not be None"
    
    print(f"✓ Computed {len(features)} finance features for TESTCOIN")
    
def test_iot_features():
    """Test IoT device features"""
    defs = load_registry("feature_registry") 
    engine = SlidingWindowFeatureEngine(defs)
    
    # Test IoT features
    for i in range(8):
        event = wrap_event(
            source="test",
            domain="iot",
            entity_type="device", 
            entity_id="dev_test_001",
            data={
                "temp_c": 45.0 + i * 2,
                "vibration_rms": 2.5 + i * 0.5,
                "power_kw": 10.0 + i * 0.3
            }
        )
        engine.add_event(event)
        time.sleep(0.05)
    
    features = engine.get_features("dev_test_001", "iot")
    assert len(features) > 0, "Should compute IoT features"
    
    print(f"✓ Computed {len(features)} IoT features for dev_test_001")

def test_engine_stats():
    """Test engine statistics"""
    defs = load_registry("feature_registry")
    engine = SlidingWindowFeatureEngine(defs)
    
    # Add some events
    for i in range(3):
        event = wrap_event(
            source="test",
            domain="finance",
            entity_type="symbol", 
            entity_id=f"TEST{i}",
            data={"price": 100.0 + i}
        )
        engine.add_event(event)
    
    stats = engine.get_stats()
    assert "total_entities" in stats
    assert "total_events" in stats  
    assert "feature_definitions" in stats
    assert stats["total_entities"] >= 1
    assert stats["total_events"] >= 3
    
    print(f"✓ Engine stats: {stats}")

if __name__ == "__main__":
    test_feature_compute_basic()
    test_iot_features() 
    test_engine_stats()
    print("All feature engine tests passed!")