

import pandas as pd


def build_metrics_dataset(cpu_result, memory_result):
    """
    Convert Prometheus CPU and memory range results
    into a structured Pandas DataFrame.
    """

    if not cpu_result or not memory_result:
        raise ValueError("CPU or memory metrics are empty")

    cpu_values = cpu_result[0].get("values", [])
    memory_values = memory_result[0].get("values", [])

    if not cpu_values or not memory_values:
        raise ValueError("No historical metric samples available")

    cpu_df = pd.DataFrame(
        cpu_values,
        columns=["timestamp", "cpu_usage_percent"]
    )

    memory_df = pd.DataFrame(
        memory_values,
        columns=["timestamp", "memory_usage_percent"]
    )

    cpu_df["timestamp"] = cpu_df["timestamp"].astype(float)
    memory_df["timestamp"] = memory_df["timestamp"].astype(float)

    cpu_df["cpu_usage_percent"] = (
        cpu_df["cpu_usage_percent"].astype(float)
    )

    memory_df["memory_usage_percent"] = (
        memory_df["memory_usage_percent"].astype(float)
    )

    dataset = pd.merge(
        cpu_df,
        memory_df,
        on="timestamp",
        how="inner"
    )

    dataset = dataset.sort_values("timestamp").reset_index(drop=True)

    return dataset

