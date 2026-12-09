
class SeverityClassifier:
    """
    Classify infrastructure anomalies based on
    CPU and memory utilization thresholds.
    """

    def classify(self, cpu_usage, memory_usage):

        if cpu_usage >= 90 or memory_usage >= 90:
            return "critical"

        elif cpu_usage >= 75 or memory_usage >= 80:
            return "warning"

        return "normal"
