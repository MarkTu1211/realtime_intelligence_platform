from prometheus_client import Counter, Histogram, Gauge
import time

# Metrics definitions
ingest_events_total = Counter("ingest_events_total", "Total ingested events", ["domain", "entity"])
feature_compute_latency = Histogram("feature_compute_latency_ms", "Feature compute latency (ms)", 
                                   buckets=(5, 10, 25, 50, 100, 200, 400, 800, 1600))
replay_diff_ratio = Histogram("replay_diff_ratio", "Replay diff ratio distribution")
active_entities = Gauge("active_entities_total", "Number of active entities", ["domain"])
feature_cache_size = Gauge("feature_cache_size", "Feature cache size")

class MetricsCollector:
    """Centralized metrics collection"""
    
    @staticmethod
    def increment_ingest_events(domain: str, entity: str):
        """Increment ingested events counter"""
        ingest_events_total.labels(domain=domain, entity=entity).inc()
    
    @staticmethod
    def record_feature_compute_time(latency_ms: float):
        """Record feature computation latency"""
        feature_compute_latency.observe(latency_ms)
    
    @staticmethod
    def record_replay_diff(diff_ratio: float):
        """Record replay consistency difference ratio"""
        replay_diff_ratio.observe(diff_ratio)
    
    @staticmethod
    def update_active_entities(domain: str, count: int):
        """Update active entities gauge"""
        active_entities.labels(domain=domain).set(count)
    
    @staticmethod
    def update_cache_size(size: int):
        """Update feature cache size"""
        feature_cache_size.set(size)