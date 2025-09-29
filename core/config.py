import os

KAFKA_BROKERS = os.getenv("KAFKA_BROKERS", "localhost:9092")
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
CLICKHOUSE_HOST = os.getenv("CLICKHOUSE_HOST", "localhost")
PLATFORM_MODE = os.getenv("PLATFORM_MODE", "finance")

# Feature Engine Settings
MAX_WINDOW_SECONDS = int(os.getenv("MAX_WINDOW_SECONDS", "86400"))  # 24 hours
FEATURE_REGISTRY_PATH = os.getenv("FEATURE_REGISTRY_PATH", "feature_registry")

# API Settings
API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", "8088"))

# Observability
METRICS_ENABLED = os.getenv("METRICS_ENABLED", "true").lower() == "true"
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")