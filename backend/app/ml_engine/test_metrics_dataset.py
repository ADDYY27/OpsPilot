
from datetime import datetime, timedelta, timezone

from backend.app.integrations.prometheus_client import (
    query_prometheus_range
)
from backend.app.ml_engine.metrics_dataset import (
    build_metrics_dataset
)

end_time = datetime.now(timezone.utc)
start_time = end_time - timedelta(minutes=30)

cpu_query = (
    '100 - (avg by (instance) '
    '(rate(node_cpu_seconds_total{mode="idle"}[5m])) * 100)'
)

memory_query = (
    '(1 - (node_memory_MemAvailable_bytes '
    '/ node_memory_MemTotal_bytes)) * 100'
)

print("Fetching historical metrics...")

cpu_result = query_prometheus_range(
    cpu_query,
    start_time.timestamp(),
    end_time.timestamp(),
    "15s"
)

memory_result = query_prometheus_range(
    memory_query,
    start_time.timestamp(),
    end_time.timestamp(),
    "15s"
)

dataset = build_metrics_dataset(cpu_result, memory_result)

print("\nDataset Preview:")
print(dataset.head())

print("\nDataset Information:")
print(dataset.info())

print("\nDataset Statistics:")
print(dataset[["cpu_usage_percent", "memory_usage_percent"]].describe())

print("\nTotal Samples:", len(dataset))
