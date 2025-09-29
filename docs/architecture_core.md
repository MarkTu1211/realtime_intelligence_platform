# Core Architecture (Interview Edition)

## System Overview

```mermaid
flowchart LR
    A[Data Sources] --> B[Ingestion Layer]
    B --> C[Event Envelope]
    C --> D[Feature Registry]  
    D --> E[Sliding Window Engine]
    E --> F[Feature Store]
    E --> G[Anomaly Detection]
    G --> H[Models & Strategies]
    H --> I[API Gateway]
    
    J[Replay Engine] --> E
    K[RAG Service] --> I
    L[Observability] --> E
    
    subgraph "Data Sources"
        A1[Finance APIs]
        A2[IoT Sensors] 
        A3[Security Logs]
        A4[Energy Meters]
        A5[Robot Telemetry]
    end
    
    subgraph "Models"
        H1[Backtest Engine]
        H2[Maintenance Predictor]
        H3[Anomaly Classifier]
    end
```

## Key Components

### 1. Unified Event Envelope
- **Purpose**: Standardize event format across all domains
- **Schema**: `{source, domain, entity, timestamp_ms, event_type, data, envelope_id}`
- **Benefits**: Consistent processing, easier replay, unified metrics

### 2. Feature Registry (YAML-driven)
- **Purpose**: Declarative feature definitions
- **Format**: Domain-specific YAML files with feature specifications
- **Features**: Sliding window aggregations, cross-domain compatibility

### 3. Sliding Window Feature Engine
- **Purpose**: Real-time feature computation on streaming data
- **Capabilities**: Time-based windows, multiple aggregation functions
- **Storage**: In-memory with planned Redis persistence

### 4. Multi-Domain Support
- **Finance**: Price volatility, momentum, trading signals
- **IoT**: Temperature trends, vibration analysis, maintenance scoring
- **Robotics**: Motion smoothness, task completion rates
- **Energy**: Load forecasting, frequency stability
- **Security**: Authentication patterns, threat detection

## Data Flow

1. **Ingestion**: Events arrive via REST API or Kafka streams
2. **Envelope**: Wrapped in standardized envelope format
3. **Routing**: Directed to appropriate domain processors
4. **Windowing**: Added to time-based sliding windows
5. **Computation**: Features computed using registry definitions
6. **Storage**: Cached for API queries and model consumption
7. **Anomaly Detection**: Statistical analysis for outliers
8. **API Exposure**: RESTful endpoints for feature queries

## Scalability Design

- **Horizontal**: Domain-specific processing can be distributed
- **Temporal**: Sliding windows handle infinite streams
- **Storage**: Tiered (memory → Redis → ClickHouse)
- **Replay**: Event sourcing enables full system replay

## Integration Points

### External Systems
- **Kafka**: Event streaming (planned)
- **Redis**: Feature caching and pub/sub
- **ClickHouse**: Historical analytics
- **Prometheus**: Metrics and monitoring

### Internal APIs
- **Feature Query**: `/api/features/{domain}/{entity}`
- **Event Ingestion**: `/api/ingest/simple`
- **Backtest**: `/api/backtest/run`
- **RAG Query**: `/api/rag/query`
- **Replay**: `/api/replay/sample`

## Technology Stack

- **Framework**: FastAPI (Python)
- **Processing**: In-memory sliding windows
- **Storage**: Redis + ClickHouse
- **Messaging**: Kafka
- **Observability**: Prometheus + Grafana
- **ML/AI**: scikit-learn, sentence-transformers

## Development Principles

1. **Domain Isolation**: Each domain can evolve independently
2. **Event Sourcing**: All state changes captured as events  
3. **Replay Consistency**: Historical and real-time results match
4. **Observability First**: Metrics and monitoring built-in
5. **Extensibility**: New domains via registry + YAML config