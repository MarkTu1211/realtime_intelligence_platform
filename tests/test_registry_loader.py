import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.registry_loader import load_registry

def test_load_registry():
    """Test loading feature registry from YAML files"""
    defs = load_registry("feature_registry")
    assert len(defs) >= 1, "Should load at least one feature definition"
    
    # Check names are loaded
    names = [d.name for d in defs]
    assert len(names) > 0, "Feature names should be loaded"
    
    # Check domains are present
    domains = set(d.domain for d in defs)
    expected_domains = {"finance", "iot"}
    assert expected_domains.issubset(domains), f"Expected domains {expected_domains} in {domains}"
    
    print(f"✅ Loaded {len(defs)} feature definitions across {len(domains)} domains")
    print(f"📋 Features: {names[:5]}...")  # show first 5
    print(f"🏢 Domains: {list(domains)}")

def test_feature_definition_structure():
    """Test feature definition has required fields"""
    defs = load_registry("feature_registry")
    
    for feature_def in defs[:3]:  # test first 3
        assert hasattr(feature_def, 'name'), "Feature should have name"
        assert hasattr(feature_def, 'domain'), "Feature should have domain"  
        assert hasattr(feature_def, 'entity'), "Feature should have entity"
        assert hasattr(feature_def, 'window'), "Feature should have window"
        assert hasattr(feature_def, 'agg'), "Feature should have aggregation"
        
        print(f"✅ {feature_def.name}: {feature_def.domain}.{feature_def.entity} ({feature_def.window})")

if __name__ == "__main__":
    test_load_registry()
    test_feature_definition_structure()
    print("🎉 All registry tests passed!")