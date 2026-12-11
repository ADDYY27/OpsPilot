
from datetime import datetime, timedelta, timezone

from fastapi import FastAPI, HTTPException

from backend.app.integrations.prometheus_client import (
    query_prometheus,
    query_prometheus_range
)

from backend.app.ml_engine.metrics_dataset import (
    build_metrics_dataset
)

from backend.app.ml_engine.anomaly_detector import (
    AnomalyDetector
)

from backend.app.incident_engine.severity_classifier import (
    SeverityClassifier
)

from backend.app.incident_engine.incident_manager import (
    IncidentManager
)


app = FastAPI(
    title="OpsPilot API",
    description="AI-Powered DevOps Monitoring and Incident Management Platform",
    version="0.1.0"
)

# Shared incident manager instance
# Maintains active incidents across API requests
incident_manager = IncidentManager()


@app.get("/")
def root():
    return {
        "message": "Welcome to OpsPilot",
        "status": "running",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "opspilot-backend"
    }


@app.get("/metrics/cpu")
def get_cpu_metrics():
    query = (
        '100 - (avg by (instance) '
        '(rate(node_cpu_seconds_total{mode="idle"}[5m])) * 100)'
    )

    try:
        result = query_prometheus(query)
        return {
            "metric": "cpu_usage_percent",
            "data": result
        }
    except RuntimeError as error:
        raise HTTPException(status_code=503, detail=str(error))


@app.get("/metrics/memory")
def get_memory_metrics():
    query = "node_memory_MemAvailable_bytes"

    try:
        result = query_prometheus(query)
        return {
            "metric": "available_memory_bytes",
            "data": result
        }
    except RuntimeError as error:
        raise HTTPException(status_code=503, detail=str(error))


@app.get("/ml/anomalies")
def detect_metric_anomalies():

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

    try:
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

        dataset = build_metrics_dataset(
            cpu_result,
            memory_result
        )

        if len(dataset) < 20:
            raise HTTPException(
                status_code=503,
                detail="Insufficient historical metrics for anomaly detection"
            )

        features = dataset[
            ["cpu_usage_percent", "memory_usage_percent"]
        ]

        # ML-based anomaly detection
        detector = AnomalyDetector(contamination=0.05)
        detector.train(features)

        predictions = detector.predict(features)

        dataset["anomaly_status"] = [
            result["status"] for result in predictions
        ]

        dataset["anomaly_score"] = [
            result["anomaly_score"] for result in predictions
        ]

        # Rule-based severity classification
        severity_classifier = SeverityClassifier()

        dataset["severity"] = [
            severity_classifier.classify(
                cpu_usage=row.cpu_usage_percent,
                memory_usage=row.memory_usage_percent
            )
            for row in dataset.itertuples()
        ]

        # Filter detected anomalies
        anomalies = dataset[
            dataset["anomaly_status"] == "anomaly"
        ]

        # Create or reuse structured incident records
        incidents_by_id = {}

        for row in anomalies.itertuples():

            incident = incident_manager.create_incident({
                "timestamp": float(row.timestamp),
                "cpu_usage_percent": row.cpu_usage_percent,
                "memory_usage_percent": row.memory_usage_percent,
                "anomaly_status": row.anomaly_status,
                "severity": row.severity,
                "anomaly_score": row.anomaly_score
            })

            if incident:
                incidents_by_id[incident["incident_id"]] = incident

        # Keep only unique incident records
        incidents = list(incidents_by_id.values())

        latest = dataset.iloc[-1]

        return {
            "status": "success",
            "total_samples": len(dataset),

            "total_anomalies": len(anomalies),

            "total_incidents": len(incidents),

            "anomalies": [
                {
                    "timestamp": datetime.fromtimestamp(
                        row.timestamp,
                        tz=timezone.utc
                    ).isoformat(),
                    "cpu_usage_percent": round(
                        float(row.cpu_usage_percent), 2
                    ),
                    "memory_usage_percent": round(
                        float(row.memory_usage_percent), 2
                    ),
                    "anomaly_status": row.anomaly_status,
                    "severity": row.severity,
                    "anomaly_score": float(row.anomaly_score)
                }
                for row in anomalies.itertuples()
            ],

            "incidents": incidents,

            "latest_observation": {
                "timestamp": datetime.fromtimestamp(
                    float(latest["timestamp"]),
                    tz=timezone.utc
                ).isoformat(),
                "cpu_usage_percent": round(
                    float(latest["cpu_usage_percent"]), 2
                ),
                "memory_usage_percent": round(
                    float(latest["memory_usage_percent"]), 2
                ),
                "anomaly_status": latest["anomaly_status"],
                "severity": latest["severity"],
                "anomaly_score": float(latest["anomaly_score"])
            }
        }

    except HTTPException:
        raise

    except (RuntimeError, ValueError) as error:
        raise HTTPException(
            status_code=503,
            detail=str(error)
        )
