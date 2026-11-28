
from datetime import datetime, timedelta, timezone

from backend.app.integrations.prometheus_client import (
    query_prometheus_range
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

start = start_time.timestamp()
end = end_time.timestamp()

print("Fetching historical CPU metrics...")

cpu_data = query_prometheus_range(
    cpu_query,
    start,
    end,
    "15s"
)

print("CPU results:", cpu_data)

print("\nFetching historical memory metrics...")

memory_data = query_prometheus_range(
    memory_query,
    start,
    end,
    "15s"
)

print("Memory results:", memory_data)
