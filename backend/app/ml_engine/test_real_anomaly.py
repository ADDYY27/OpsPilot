

from datetime import datetime, timedelta, timezone

from backend.app.integrations.prometheus_client import (
    query_prometheus_range
)
from backend.app.ml_engine.metrics_dataset import (
    build_metrics_dataset
)
from backend.app.ml_engine.anomaly_detector import AnomalyDetector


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

print("Fetching real infrastructure metrics...")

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

print("\nRaw Prometheus Sample Counts:")
print("CPU samples:", len(cpu_result[0].get("values", [])))
print("Memory samples:", len(memory_result[0].get("values", [])))


print("\nCPU time range:")
print("First:", cpu_result[0]["values"][0][0])
print("Last:", cpu_result[0]["values"][-1][0])

print("\nMemory time range:")
print("First:", memory_result[0]["values"][0][0])
print("Last:", memory_result[0]["values"][-1][0])






dataset = build_metrics_dataset(cpu_result, memory_result)

print(f"\nTotal observations: {len(dataset)}")

features = dataset[
    ["cpu_usage_percent", "memory_usage_percent"]
]

detector = AnomalyDetector(contamination=0.05)
detector.train(features)

results = detector.predict(features)

dataset["anomaly_status"] = [
    result["status"] for result in results
]

dataset["anomaly_score"] = [
    result["anomaly_score"] for result in results
]

print("\nReal Infrastructure Anomaly Detection:")
print(dataset.tail(15).to_string(index=False))

print("\nDetected Anomalies:")
print(
    dataset[dataset["anomaly_status"] == "anomaly"]
    .to_string(index=False)
)







print("\nAnomaly Summary:")
print(dataset["anomaly_status"].value_counts())
