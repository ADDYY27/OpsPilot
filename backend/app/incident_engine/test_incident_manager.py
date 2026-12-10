
from backend.app.incident_engine.incident_manager import IncidentManager


manager = IncidentManager()

test_cases = [
    {
        "name": "Critical CPU anomaly",
        "observation": {
            "cpu_usage_percent": 96.1,
            "memory_usage_percent": 41.23,
            "anomaly_status": "anomaly",
            "severity": "critical",
            "anomaly_score": -0.12
        },
        "should_create": True
    },
    {
        "name": "Warning anomaly",
        "observation": {
            "cpu_usage_percent": 78.5,
            "memory_usage_percent": 50.0,
            "anomaly_status": "anomaly",
            "severity": "warning",
            "anomaly_score": -0.03
        },
        "should_create": True
    },
    {
        "name": "Normal observation",
        "observation": {
            "cpu_usage_percent": 45.0,
            "memory_usage_percent": 50.0,
            "anomaly_status": "normal",
            "severity": "normal",
            "anomaly_score": 0.18
        },
        "should_create": False
    }
]

print("OpsPilot Incident Manager Tests\n")

for test in test_cases:
    incident = manager.create_incident(test["observation"])

    passed = (
        incident is not None
        if test["should_create"]
        else incident is None
    )

    print(
        f"{test['name']} | "
        f"{'PASS' if passed else 'FAIL'}"
    )

    if incident:
        print("Incident ID:", incident["incident_id"])
        print("Title:", incident["title"])
        print("Severity:", incident["severity"])
        print("Status:", incident["status"])
        print()
