
import httpx

PROMETHEUS_URL = "http://localhost:19090"


def query_prometheus(query: str):
    """
    Execute an instant PromQL query against Prometheus.
    """
    try:
        response = httpx.get(
            f"{PROMETHEUS_URL}/api/v1/query",
            params={"query": query},
            timeout=10.0
        )

        response.raise_for_status()
        result = response.json()

        if result.get("status") != "success":
            raise RuntimeError("Prometheus query was unsuccessful")

        return result["data"]["result"]

    except httpx.HTTPError as error:
        raise RuntimeError(
            f"Unable to connect to Prometheus: {error}"
        ) from error
