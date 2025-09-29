# Core Architecture (Interview Edition)

## Overview
This platform demonstrates a unified real-time intelligence system that can rapidly adapt across multiple domains: Finance, Industrial IoT, Robotics, Energy/Smart Transportation, and Security. The core value proposition is **platform abstraction + cross-domain reusability + local language AI support**.

## Architecture Layers

```mermaid
flowchart TB
    subgraph "Ingestion Layer"
        A1[Market Data WebSocket]
        A2[IoT Device Simulator]
        A3[ROS2 Bridge]
        A4[Energy Meter Gateway]
        A5[Security Log Collector]
    end
    
    subgraph "Event Streaming"
        B[Kafka Topics<br/>market.ticks, iot.telemetry,<br/>robotics.nav, energy.meter,<br/>security.auth]
    end
    
    subgraph "Stream Processing"
        C1[Feature Engine<br/>Sliding Windows]
        C2[Anomaly Detector<br/>Statistical + Rules]
        C3[Sentiment Pipeline<br/>Text → Factors]
    end
    
    subgraph "Storage Layer"
        D1[Redis<br/>Hot Features]
        D2[ClickHouse<br/>Historical Data]
        D3[Vector DB<br/>RAG Embeddings]
    end
    
    subgraph "Intelligence Layer"
        E1[Simulation Engine<br/>Strategy/Maintenance/Dispatch]
        E2[Cantonese RAG<br/>Knowledge → Features]
        E3[Replay & Audit<br/>Consistency Verification]
    end
    
    subgraph "API & Observability"
        F1[Unified REST API]
        F2[Prometheus Metrics]
        F3[Grafana Dashboards]
    end
    
    A1 --> B
    A2 --> B
    A3 --> B
    A4 --> B
    A5 --> B
    
    B --> C1
    B --> C2
    B --> C3
    
    C1 --> D1
    C1 --> D2
    C2 --> D1
    C3 --> D3
    
    D1 --> E1
    D2 --> E1
    D3 --> E2
    
    E1 --> F1
    E2 --> F1
    E3 --> F1
    
    F1 --> F2
    F2 --> F3
```

## Core Components

### 1. Unified Event Envelope
Every event follows a standard structure:
- **Envelope**: `{source, version, ingest_ts, trace_id}`
- **Context**: `{domain, entity_type, entity_id}`
- **Data**: Domain-specific payload

### 2. Feature Registry (YAML DSL)
Declarative feature definitions across domains:
```yaml
features:
  - name: volatility_5m
    entity: symbol
    domain: finance
    window: 5m
    agg: std(price)/avg(price)
```

### 3. Sliding Window Feature Engine
- In-memory event buffers per entity
- Configurable window sizes (5m, 15m, 1h, 24h)
- Automatic cache invalidation
- P95 compute latency < 1s

### 4. Cross-Domain Simulation Runner
Unified abstraction for:
- **Finance**: Strategy backtesting
- **Industrial**: Maintenance strategy simulation
- **Robotics**: Navigation/policy episodes
- **Energy**: Microgrid dispatch optimization
- **Security**: Alert noise reduction strategies

### 5. Cantonese RAG Pipeline
- Local corpus (maintenance, security, energy SOPs)
- Intent/urgency extraction → structured features
- Bilingual (Cantonese/English/Chinese) support

## Key Metrics & Performance

| Metric | Target | Purpose |
|--------|---------|---------|
| Ingestion → Feature P95 | < 0.9s | Real-time responsiveness |
| Feature API P95 | < 15ms | Online decision support |
| Replay Consistency | ≥ 99% | Auditability |
| Anomaly Precision | 75-85% | Alert quality |
| RAG Query P95 | < 600ms | Knowledge retrieval |

## Platform Modes

The platform supports domain-specific modes via environment variable:

```bash
PLATFORM_MODE=finance    # Financial market focus
PLATFORM_MODE=industrial # Manufacturing & IoT
PLATFORM_MODE=robotics   # Robot telemetry & navigation
PLATFORM_MODE=energy     # Smart grid & transportation
PLATFORM_MODE=security   # Threat detection & compliance
PLATFORM_MODE=full       # All domains enabled
```

## Domain Adaptation Examples

### Finance → Industrial
- `price_volatility` → `vibration_deviation`
- `volume_surge` → `power_spike`
- `sentiment_factor` → `maintenance_intent`

### Robotics → Energy  
- `navigation_replan` → `load_rebalance`
- `joint_temperature` → `battery_temperature`
- `collision_risk` → `grid_stability`

## Extensibility Points

### Adding a New Domain (5 steps):
1. **Schema**: Define event structure in envelope
2. **Ingestion**: Create domain adapter → Kafka
3. **Features**: Add `domain_features.yaml`
4. **Simulation**: (Optional) Create strategy simulator
5. **Dashboard**: Add Grafana panel template

### Adding New Features:
1. Update YAML: `feature_registry/domain_features.yaml`
2. System auto-loads on restart
3. No code changes required

## Technology Stack

| Layer | Technology | Purpose |
|-------|------------|---------|
| API | FastAPI + uvicorn | High-performance async API |
| Streaming | Kafka (planned) | Event durability & replay |
| Storage | Redis + ClickHouse | Hot/cold data tiering |
| Features | Custom Python engine | Sliding window aggregation |
| RAG | Sentence Transformers | Semantic search |
| Monitoring | Prometheus + Grafana | Observability |
| Testing | pytest | Quality assurance |

## Real-Time Event Flow Example

1. **Event Ingestion**: IoT device temperature spike
2. **Feature Computation**: `temp_rise_rate_5m` exceeds threshold
3. **Anomaly Detection**: Statistical Z-score triggers alert
4. **Simulation**: Maintenance strategy comparison
5. **RAG Enhancement**: Query returns maintenance SOP
6. **Decision**: Generate structured maintenance recommendation
7. **Audit**: Event → decision chain logged for replay

## Replay & Consistency

The platform ensures auditability through:
- **Offset-based replay** of historical events
- **Feature recalculation** using same logic
- **Difference reporting** with configurable thresholds
- **Trace ID tracking** for end-to-end debugging

This guarantees that decisions can be reproduced and verified, critical for enterprise deployment.

## Value Proposition for HKPC

1. **Rapid PoC Development**: Same platform → multiple industries
2. **Local Language Support**: Cantonese/Chinese knowledge integration
3. **Engineering Excellence**: Low latency + high consistency
4. **Extensible Architecture**: New domains in days, not months
5. **Enterprise Ready**: Audit trails + observability + security