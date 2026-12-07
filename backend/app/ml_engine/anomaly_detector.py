
from sklearn.ensemble import IsolationForest


class AnomalyDetector:
    """
    Detect unusual infrastructure metric patterns
    using the Isolation Forest algorithm.
    """

    def __init__(self, contamination=0.05):
        self.model = IsolationForest(
            n_estimators=100,
            contamination=contamination,
            random_state=42
        )

    def train(self, metric_data):
        self.model.fit(metric_data)

    def predict(self, metric_data):
        predictions = self.model.predict(metric_data)
        scores = self.model.decision_function(metric_data)

        results = []

        for prediction, score in zip(predictions, scores):
            results.append({
                "status": (
                    "anomaly" if prediction == -1 else "normal"
                ),
                "anomaly_score": round(float(score), 4)
            })

        return results
