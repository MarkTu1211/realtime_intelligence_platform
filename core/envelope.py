from dataclasses import dataclass, asdict
import time
import uuid
import json

@dataclass
class Envelope:
    source: str
    domain: str
    entity: str
    timestamp_ms: int
    event_type: str
    data: dict
    envelope_id: str = None
    
    def __post_init__(self):
        if self.envelope_id is None:
            self.envelope_id = str(uuid.uuid4())
    
    def to_dict(self):
        return asdict(self)
    
    def to_json(self):
        return json.dumps(self.to_dict())

def wrap_event(source: str, domain: str, entity: str, event_type: str, data: dict):
    """Create standardized event envelope"""
    return Envelope(
        source=source,
        domain=domain,
        entity=entity,
        timestamp_ms=int(time.time() * 1000),
        event_type=event_type,
        data=data
    )