
from backend.app.incident_engine.severity_classifier import SeverityClassifier


classifier = SeverityClassifier()

test_cases = [
    (45, 50, "normal"),
    (78, 60, "warning"),
    (60, 85, "warning"),
    (95, 70, "critical"),
    (65, 95, "critical"),
    (90, 90, "critical"),
]

print("OpsPilot Severity Classification Tests\n")

for cpu, memory, expected in test_cases:
    result = classifier.classify(cpu, memory)

    status = "PASS" if result == expected else "FAIL"

    print(
        f"CPU={cpu}%, Memory={memory}% | "
        f"Expected={expected}, Actual={result} | {status}"
    )
