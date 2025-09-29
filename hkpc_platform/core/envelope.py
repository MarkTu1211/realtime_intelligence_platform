from dataclasses import dataclass, asdict
from typing import Dict, Any
import time
import uuid
import json

@dataclass
class Envelope:
    source: str
    version: str
    ingest_ts: int
    trace_id: str

@dataclass  
class Context:
    domain: str
    entity_type: str
    entity_id: str

@dataclass
class Event:
    envelope: Envelope
    context: Context
    data: Dict[str, Any]

def wrap_event(source: str, domain: str, entity_type: str, entity_id: str, data: Dict[str, Any], version: str = "1.0") -> Event:
    """Wrap raw data into standardized event format"""
    envelope = Envelope(
        source=source,
        version=version,
        ingest_ts=int(time.time() * 1000),
        trace_id=f"trc-{uuid.uuid4().hex[:8]}"
    )
    
    context = Context(
        domain=domain,
        entity_type=entity_type,
        entity_id=entity_id
    )
    
    return Event(envelope=envelope, context=context, data=data)

def event_to_json(event: Event) -> str:
    """Convert event to JSON string"""
    return json.dumps(asdict(event))

def event_from_json(json_str: str) -> Event:
    """Parse event from JSON string"""
    data = json.loads(json_str)
    return Event(
        envelope=Envelope(**data['envelope']),
        context=Context(**data['context']),
        data=data['data']
    )