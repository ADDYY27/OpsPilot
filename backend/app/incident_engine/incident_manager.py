
from datetime import datetime, timezone
from uuid import uuid4


class IncidentManager:
    """
    Convert detected infrastructure anomalies
    into structured incident records.
    """

    def create_incident(self, observation):

        if observation.get("anomaly_status") != "anomaly":
            return None

        cpu_usage = float(observation["cpu_usage_percent"])
        memory_usage = float(observation["memory_usage_percent"])
        severity = observation["severity"]

        if cpu_usage >= 90:
            title = "High CPU Usage Detected"
            description = (
                f"CPU utilization reached {cpu_usage}%."
            )

        elif memory_usage >= 90:
            title = "High Memory Usage Detected"
            description = (
                f"Memory utilization reached {memory_usage}%."
            )

        else:
            title = "Infrastructure Anomaly Detected"
            description = (
                f"Unusual infrastructure behavior detected. "
                f"CPU: {cpu_usage}%, Memory: {memory_usage}%."
            )

        return {
            "incident_id": f"INC-{uuid4().hex[:8].upper()}",
            "title": title,
            "description": description,
            "severity": severity,
            "status": "open",
            "cpu_usage_percent": cpu_usage,
            "memory_usage_percent": memory_usage,
            "anomaly_score": observation.get("anomaly_score"),
            "created_at": datetime.now(timezone.utc).isoformat()
        }
