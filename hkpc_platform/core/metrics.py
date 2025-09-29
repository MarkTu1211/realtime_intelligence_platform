from prometheus_client import Counter, Histogram, Gauge
import time

# Ingestion metrics
ingest_events_total = Counter("ingest_events_total", "Total ingested events", ["domain", "entity_type"])
ingest_lag_seconds = Histogram("ingest_lag_seconds", "Ingestion lag in seconds", buckets=(0.1, 0.5, 1.0, 2.0, 5.0, 10.0))

# Feature computation metrics
feature_compute_latency = Histogram("feature_compute_latency_ms", "Feature compute latency (ms)", 
                                   buckets=(5, 10, 25, 50, 100, 200, 400, 800, 1600))
feature_cache_hits = Counter("feature_cache_hits_total", "Feature cache hits")
feature_cache_misses = Counter("feature_cache_misses_total", "Feature cache misses")

# Anomaly detection metrics
anomaly_detected_total = Counter("anomaly_detected_total", "Total anomalies detected", ["domain", "type"])
anomaly_detection_latency = Histogram("anomaly_detection_latency_ms", "Anomaly detection latency (ms)")

# Replay metrics
replay_diff_ratio = Histogram("replay_diff_ratio", "Replay diff ratio distribution")
replay_consistency_ratio = Gauge("replay_consistency_ratio", "Current replay consistency ratio")

# API metrics  
api_requests_total = Counter("api_requests_total", "Total API requests", ["method", "endpoint", "status"])
api_request_latency = Histogram("api_request_latency_ms", "API request latency (ms)")

# System metrics
active_entities = Gauge("active_entities_total", "Number of active entities")
cached_features = Gauge("cached_features_total", "Number of cached features")
memory_events_total = Gauge("memory_events_total", "Total events in memory")

class MetricsCollector:
    """Helper class to collect and export metrics"""
    
    @staticmethod
    def record_event_ingested(domain: str, entity_type: str):
        """Record an event ingestion"""
        ingest_events_total.labels(domain=domain, entity_type=entity_type).inc()
    
    @staticmethod  
    def record_feature_computed(latency_ms: float, cache_hit: bool = False):
        """Record feature computation"""
        feature_compute_latency.observe(latency_ms)
        if cache_hit:
            feature_cache_hits.inc()
        else:
            feature_cache_misses.inc()
    
    @staticmethod
    def record_anomaly_detected(domain: str, anomaly_type: str):
        """Record anomaly detection"""
        anomaly_detected_total.labels(domain=domain, type=anomaly_type).inc()
    
    @staticmethod
    def record_api_request(method: str, endpoint: str, status_code: int, latency_ms: float):
        """Record API request"""
        api_requests_total.labels(method=method, endpoint=endpoint, status=status_code).inc()
        api_request_latency.observe(latency_ms)
    
    @staticmethod
    def update_system_stats(entities: int, cached_features_count: int, events_count: int):
        """Update system statistics"""
        active_entities.set(entities)
        cached_features.set(cached_features_count)
        memory_events_total.set(events_count)