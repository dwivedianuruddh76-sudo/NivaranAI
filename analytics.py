import pandas as pd


def compute_metrics(df):
    metrics = {}
    metrics["total"] = len(df)
    if df.empty:
        empty_col = pd.Series(dtype=str)
        metrics.update(
            {
                "pending": 0,
                "resolved": 0,
                "reopened": 0,
                "closed": 0,
                "repeat": 0,
                "by_department": empty_col,
                "by_district": empty_col,
                "monthly": pd.DataFrame(columns=["date", "count"]),
                "top_recurring": pd.DataFrame(columns=["category", "district", "count"]),
                "resolution_quality": empty_col,
            }
        )
        return metrics

    status_col = df["status"].fillna("Unknown")
    metrics["pending"] = int((status_col == "Pending").sum())
    metrics["resolved"] = int((status_col == "Resolved").sum())
    metrics["reopened"] = int((status_col == "Reopened").sum())
    metrics["closed"] = int((status_col == "Closed").sum())

    df = df.copy()
    df["date_parsed"] = pd.to_datetime(df["date"], errors="coerce")
    df["month"] = df["date_parsed"].dt.to_period("M").astype(str)

    # Repeat complaints: same category + district appearing more than once
    repeat_keys = df.groupby(["category", "district"]).size().reset_index(name="count")
    repeat_keys = repeat_keys[repeat_keys["count"] > 1].sort_values("count", ascending=False)
    metrics["repeat"] = int(repeat_keys["count"].sum())
    metrics["top_recurring"] = repeat_keys.head(10)
    metrics["top_recurring_cols"] = ["category", "district", "count"]

    metrics["by_department"] = df["department"].value_counts()
    metrics["by_district"] = df["district"].value_counts()
    metrics["monthly"] = df["month"].value_counts().sort_index().reset_index()
    metrics["monthly"].columns = ["date", "count"]
    if "resolution_quality" in df.columns:
        metrics["resolution_quality"] = df["resolution_quality"].value_counts()
    else:
        metrics["resolution_quality"] = pd.Series(dtype=str)
    return metrics


def get_repeat_complaints(df):
    df = df.copy()
    counts = df.groupby(["category", "district"]).size().reset_index(name="repeat_count")
    repeat_keys = set(map(tuple, counts[counts["repeat_count"] > 1][["category", "district"]].values))
    df["key"] = list(zip(df["category"], df["district"]))
    return df[df["key"].apply(lambda k: k in repeat_keys)].drop(columns=["key"])