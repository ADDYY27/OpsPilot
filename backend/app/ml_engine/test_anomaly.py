
from backend.app.ml_engine.anomaly_detector import AnomalyDetector

# Sample infrastructure data:
# Each row = [CPU usage %, Memory usage %]
metric_data = [
    [10, 35],
    [12, 38],
    [11, 36],
    [15, 40],
    [13, 37],
    [14, 39],
    [9, 34],
    [12, 36],
    [16, 42],
    [11, 38],
    [95, 96],
    [98, 94]
]

detector = AnomalyDetector(contamination=0.10)

# Train the model
detector.train(metric_data)

# Predict anomalies
results = detector.predict(metric_data)

for index, (metrics, result) in enumerate(zip(metric_data, results)):
    print(
        f"Sample {index + 1}: "
        f"CPU={metrics[0]}%, "
        f"Memory={metrics[1]}%, "
        f"Status={result['status']}, "
        f"Score={result['anomaly_score']}"
    )
