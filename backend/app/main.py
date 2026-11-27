
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException

from backend.app.integrations.prometheus_client import query_prometheus

app = FastAPI(
    title="OpsPilot API",
    description="AI-Powered DevOps Monitoring and Incident Management Platform",
    version="0.1.0"
)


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
