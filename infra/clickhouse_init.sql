CREATE DATABASE IF NOT EXISTS intelligence_platform;

USE intelligence_platform;

-- Events table for historical storage
CREATE TABLE IF NOT EXISTS events (
    envelope_id String,
    source String,
    domain String,
    entity String,
    timestamp_ms UInt64,
    event_type String,
    data String,
    ingestion_time DateTime DEFAULT now()
) ENGINE = MergeTree()
ORDER BY (domain, entity, timestamp_ms)
PARTITION BY toYYYYMM(fromUnixTimestamp64Milli(timestamp_ms));

-- Features table for computed feature storage
CREATE TABLE IF NOT EXISTS features (
    domain String,
    entity String,
    feature_name String,
    feature_value Float64,
    window_end_ms UInt64,
    computation_time DateTime DEFAULT now()
) ENGINE = ReplacingMergeTree()
ORDER BY (domain, entity, feature_name, window_end_ms)
PARTITION BY toYYYYMM(fromUnixTimestamp64Milli(window_end_ms));

-- Anomalies table
CREATE TABLE IF NOT EXISTS anomalies (
    domain String,
    entity String,
    anomaly_type String,
    severity String,
    score Float64,
    timestamp_ms UInt64,
    details String,
    detection_time DateTime DEFAULT now()
) ENGINE = MergeTree()
ORDER BY (domain, timestamp_ms)
PARTITION BY toYYYYMM(fromUnixTimestamp64Milli(timestamp_ms));

-- Metrics table for observability
CREATE TABLE IF NOT EXISTS metrics (
    metric_name String,
    metric_value Float64,
    labels Map(String, String),
    timestamp_ms UInt64
) ENGINE = MergeTree()
ORDER BY (metric_name, timestamp_ms)
PARTITION BY toYYYYMM(fromUnixTimestamp64Milli(timestamp_ms));