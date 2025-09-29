import os

KAFKA_BROKERS = os.getenv("KAFKA_BROKERS", "localhost:9092")
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
CLICKHOUSE_HOST = os.getenv("CLICKHOUSE_HOST", "localhost")
CLICKHOUSE_PORT = int(os.getenv("CLICKHOUSE_PORT", "8123"))
PLATFORM_MODE = os.getenv("PLATFORM_MODE", "finance")

# Feature registry paths
FEATURE_REGISTRY_DIR = "feature_registry"

# Window sizes in seconds
WINDOW_SIZES = {
    "5m": 300,
    "15m": 900,
    "1h": 3600,
    "24h": 86400
}

# Anomaly detection settings
ANOMALY_THRESHOLD_Z = 3.0
MIN_POINTS_FOR_STATS = 8

# API settings
API_HOST = os.getenv("API_HOST", "127.0.0.1")
API_PORT = int(os.getenv("API_PORT", "8088"))

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")