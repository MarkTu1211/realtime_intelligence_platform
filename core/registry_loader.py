import yaml
from pathlib import Path
from typing import List, Dict, Any

class FeatureDefinition:
    def __init__(self, name: str, entity: str, domain: str, window: str, agg: str, **kwargs):
        self.name = name
        self.entity = entity
        self.domain = domain
        self.window = window
        self.agg = agg
        self.metadata = kwargs
    
    def __repr__(self):
        return f"FeatureDef({self.name}, {self.domain}, {self.window})"

def load_registry(registry_path: str) -> List[FeatureDefinition]:
    """Load feature definitions from YAML files in registry directory"""
    features = []
    registry_dir = Path(registry_path)
    
    if not registry_dir.exists():
        print(f"Warning: Registry path {registry_path} not found")
        return features
    
    for yaml_file in registry_dir.glob("*.yaml"):
        try:
            with open(yaml_file, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)
                
            if 'features' in data:
                for feature_config in data['features']:
                    features.append(FeatureDefinition(**feature_config))
        except Exception as e:
            print(f"Error loading {yaml_file}: {e}")
    
    print(f"Loaded {len(features)} feature definitions")
    return features

def get_features_by_domain(features: List[FeatureDefinition], domain: str) -> List[FeatureDefinition]:
    """Filter features by domain"""
    return [f for f in features if f.domain == domain]