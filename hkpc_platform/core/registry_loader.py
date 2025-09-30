import yaml
from pathlib import Path
from typing import List, Dict, Any
from dataclasses import dataclass

@dataclass
class FeatureDefinition:
    name: str
    entity: str
    domain: str
    window: str
    agg: str
    description: str | None = None  # optional metadata field
    dependencies: List[str] = None

    def __post_init__(self):
        if self.dependencies is None:
            self.dependencies = []

def load_registry(registry_dir: str) -> List[FeatureDefinition]:
    """Load all feature definitions from YAML files in registry directory"""
    definitions = []
    registry_path = Path(registry_dir)
    
    if not registry_path.exists():
        print(f"Warning: Registry directory {registry_dir} not found")
        return definitions
    
    for yaml_file in registry_path.glob("*.yaml"):
        print(f"Loading features from {yaml_file}")
        try:
            with open(yaml_file, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)
                
            if 'features' in data:
                for feature_data in data['features']:
                    # Accept extra keys gracefully (e.g., description) by filtering
                    allowed = {"name","entity","domain","window","agg","description","dependencies"}
                    filtered = {k: v for k, v in feature_data.items() if k in allowed}
                    feature_def = FeatureDefinition(**filtered)
                    definitions.append(feature_def)
                    
        except Exception as e:
            print(f"Error loading {yaml_file}: {e}")
            
    return definitions

def get_features_by_domain(registry_dir: str, domain: str) -> List[FeatureDefinition]:
    """Get all features for a specific domain"""
    all_features = load_registry(registry_dir)
    return [f for f in all_features if f.domain == domain]