import pandas as pd


def generate_recommendations(cluster_info, repeat_df):
    recommendations = []
    for cid, info in sorted(cluster_info.items(), key=lambda x: -x[1]["count"]):
        label = info["label"]
        count = info["count"]
        rec = {
            "cluster": cid,
            "root_cause_hint": label,
            "affected_complaints": count,
            "priority": "High" if count >= 5 else ("Medium" if count >= 2 else "Low"),
            "intervention": (
                f"Investigate systemic '{label}' issue. "
                "Assign a senior officer to inspect the affected jurisdiction, "
                "identify the service-delivery gap, and issue a preventive directive "
                "to the concerned line department."
            ),
            "impact_tracking": "Monitor monthly repeat-complaint count in this cluster; target 30% reduction over 2 quarters.",
        }
        recommendations.append(rec)

    if repeat_df is not None and not repeat_df.empty:
        top = repeat_df.groupby(["category", "district"]).size().sort_values(ascending=False).head(3)
        for (category, district), count in top.items():
            recommendations.append(
                {
                    "cluster": "repeat-geo",
                    "root_cause_hint": f"Repeat complaints: {category} in {district}",
                    "affected_complaints": int(count),
                    "priority": "High",
                    "intervention": f"Conduct root-cause audit of {category} service delivery in {district}; establish a dedicated resolution cell.",
                    "impact_tracking": f"Track repeat complaints for {category} in {district} month-over-month.",
                }
            )
    return recommendations