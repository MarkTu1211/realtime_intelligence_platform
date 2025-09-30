from hkpc_platform.core.registry_loader import load_registry, get_features_by_domain

def test_load_registry():
    """Test loading feature registry"""
    defs = load_registry("feature_registry")
    assert len(defs) >= 1, "Should load at least one feature definition"
    
    names = [d.name for d in defs]
    assert len(names) == len(set(names)), "Feature names should be unique"
    
    # Test that we have features for different domains
    domains = set(d.domain for d in defs)
    expected_domains = {"finance", "iot", "robotics", "energy", "security"}
    assert expected_domains.issubset(domains), f"Missing domains: {expected_domains - domains}"
    
    print(f"✓ Loaded {len(defs)} features across {len(domains)} domains")

def test_get_features_by_domain():
    """Test filtering features by domain"""
    finance_features = get_features_by_domain("feature_registry", "finance")
    assert len(finance_features) > 0, "Should have finance features"
    
    for feature in finance_features:
        assert feature.domain == "finance", "All features should be finance domain"
    
    print(f"✓ Found {len(finance_features)} finance features")

if __name__ == "__main__":
    test_load_registry()
    test_get_features_by_domain()
    print("All registry loader tests passed!")