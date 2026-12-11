
from datetime import datetime, timezone
from uuid import uuid4


class IncidentManager:
    """
    Convert detected infrastructure anomalies
    into structured incident records.

    Maintains active incidents in memory
    to prevent duplicate incident creation.
    """

    def __init__(self):
        self.active_incidents = {}

    def create_incident(self, observation):

        if observation.get("anomaly_status") != "anomaly":
            return None

        cpu_usage = float(observation["cpu_usage_percent"])
        memory_usage = float(observation["memory_usage_percent"])
        severity = observation["severity"]

        if cpu_usage >= 90:
            fingerprint = "high_cpu"
            title = "High CPU Usage Detected"
            description = f"CPU utilization reached {cpu_usage}%."

        elif memory_usage >= 90:
            fingerprint = "high_memory"
            title = "High Memory Usage Detected"
            description = f"Memory utilization reached {memory_usage}%."

        else:
            fingerprint = "general_infrastructure_anomaly"
            title = "Infrastructure Anomaly Detected"
            description = (
                f"Unusual infrastructure behavior detected. "
                f"CPU: {cpu_usage}%, Memory: {memory_usage}%."
            )

        now = datetime.now(timezone.utc).isoformat()

        # Check whether an active incident already exists
        if fingerprint in self.active_incidents:

            incident = self.active_incidents[fingerprint]

            incident["occurrence_count"] += 1
            incident["last_seen"] = now
            incident["cpu_usage_percent"] = cpu_usage
            incident["memory_usage_percent"] = memory_usage
            incident["anomaly_score"] = observation.get("anomaly_score")
            incident["description"] = description

            if severity == "critical":
                incident["severity"] = "critical"

            return incident

        # Create a new incident
        incident = {
            "incident_id": f"INC-{uuid4().hex[:8].upper()}",
            "fingerprint": fingerprint,
            "title": title,
            "description": description,
            "severity": severity,
            "status": "open",
            "occurrence_count": 1,
            "cpu_usage_percent": cpu_usage,
            "memory_usage_percent": memory_usage,
            "anomaly_score": observation.get("anomaly_score"),
            "created_at": now,
            "last_seen": now
        }

        self.active_incidents[fingerprint] = incident

        return incident
