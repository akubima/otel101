CREATE TABLE IF NOT EXISTS otel.uptime
(
    ts             DateTime,
    host           LowCardinality(String),
    uptime_seconds Float64
)
ENGINE = MergeTree
PARTITION BY toYYYYMM(ts)
ORDER BY (host, ts)
TTL ts + INTERVAL 30 DAY;