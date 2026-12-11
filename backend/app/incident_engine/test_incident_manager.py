
from backend.app.incident_engine.incident_manager import IncidentManager


def test_new_incident_creation():
    manager = IncidentManager()

    observation = {
        "cpu_usage_percent": 96.1,
        "memory_usage_percent": 41.23,
        "anomaly_status": "anomaly",
        "severity": "critical",
        "anomaly_score": -0.12
    }

    incident = manager.create_incident(observation)

    assert incident is not None
    assert incident["status"] == "open"
    assert incident["occurrence_count"] == 1
    assert incident["fingerprint"] == "high_cpu"

    print("New incident creation | PASS")


def test_duplicate_incident_detection():
    manager = IncidentManager()

    first_observation = {
        "cpu_usage_percent": 96.1,
        "memory_usage_percent": 41.23,
        "anomaly_status": "anomaly",
        "severity": "critical",
        "anomaly_score": -0.12
    }

    second_observation = {
        "cpu_usage_percent": 97.5,
        "memory_usage_percent": 42.0,
        "anomaly_status": "anomaly",
        "severity": "critical",
        "anomaly_score": -0.15
    }

    first = manager.create_incident(first_observation)
    second = manager.create_incident(second_observation)

    assert first["incident_id"] == second["incident_id"]
    assert second["occurrence_count"] == 2
    assert second["cpu_usage_percent"] == 97.5

    print("Duplicate incident detection | PASS")


def test_different_incident_category():
    manager = IncidentManager()

    cpu_observation = {
        "cpu_usage_percent": 96.1,
        "memory_usage_percent": 41.23,
        "anomaly_status": "anomaly",
        "severity": "critical",
        "anomaly_score": -0.12
    }

    memory_observation = {
        "cpu_usage_percent": 40.0,
        "memory_usage_percent": 95.0,
        "anomaly_status": "anomaly",
        "severity": "critical",
        "anomaly_score": -0.10
    }

    cpu_incident = manager.create_incident(cpu_observation)
    memory_incident = manager.create_incident(memory_observation)

    assert cpu_incident["incident_id"] != memory_incident["incident_id"]
    assert memory_incident["fingerprint"] == "high_memory"
    assert memory_incident["occurrence_count"] == 1

    print("Different incident category | PASS")


def test_normal_observation():
    manager = IncidentManager()

    observation = {
        "cpu_usage_percent": 45.0,
        "memory_usage_percent": 50.0,
        "anomaly_status": "normal",
        "severity": "normal",
        "anomaly_score": 0.18
    }

    incident = manager.create_incident(observation)

    assert incident is None

    print("Normal observation | PASS")


if __name__ == "__main__":
    print("\nOpsPilot Deduplication Tests\n")

    test_new_incident_creation()
    test_duplicate_incident_detection()
    test_different_incident_category()
    test_normal_observation()

    print("\nAll deduplication tests passed!")
