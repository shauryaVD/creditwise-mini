"""Calculate synthetic process KPIs and analysis tables."""

from __future__ import annotations

from collections import Counter, defaultdict
from math import sqrt
from typing import Any

from shared import ROOT, mean, pct, read_csv, write_csv
from transform_data import median


SUMMARY_FIELDS = [
    "current_state_or_improved",
    "application_count",
    "average_cycle_time_hours",
    "median_cycle_time_hours",
    "average_wait_time_hours",
    "average_processing_time_hours",
    "first_pass_yield_pct",
    "manual_review_rate_pct",
    "rework_rate_pct",
    "missing_document_rate_pct",
    "abandonment_rate_pct",
    "sla_compliance_pct",
    "defects_per_100_applications",
    "quality_audit_pass_pct",
    "average_customer_contacts",
    "recommendation_to_application_conversion_pct",
]


def pearson(xs: list[float], ys: list[float]) -> float:
    """Return a rounded Pearson correlation with zero-variance safety."""
    if len(xs) != len(ys) or len(xs) < 2:
        return 0.0
    x_mean = sum(xs) / len(xs)
    y_mean = sum(ys) / len(ys)
    numerator = sum((x - x_mean) * (y - y_mean) for x, y in zip(xs, ys))
    denominator = sqrt(sum((x - x_mean) ** 2 for x in xs) * sum((y - y_mean) ** 2 for y in ys))
    return round(numerator / denominator, 4) if denominator else 0.0


def summarize_applications(rows: list[dict[str, str]]) -> list[dict[str, Any]]:
    """Summarize core KPIs by scenario."""
    grouped: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        grouped[row["current_state_or_improved"]].append(row)
    output: list[dict[str, Any]] = []
    for scenario in ["current", "improved"]:
        items = grouped[scenario]
        count = len(items)
        defects = sum(1 for item in items if item["defect_category"] != "None")
        card_match = sum(1 for item in items if item["recommended_card"] == item["selected_card"])
        output.append(
            {
                "current_state_or_improved": scenario,
                "application_count": count,
                "average_cycle_time_hours": mean(float(item["total_cycle_time_hours"]) for item in items),
                "median_cycle_time_hours": median([float(item["total_cycle_time_hours"]) for item in items]),
                "average_wait_time_hours": mean(float(item["total_wait_time_hours"]) for item in items),
                "average_processing_time_hours": mean(float(item["processing_time_hours"]) for item in items),
                "first_pass_yield_pct": pct(sum(1 for item in items if item["first_pass_flag"] == "1"), count),
                "manual_review_rate_pct": pct(sum(1 for item in items if item["manual_review_flag"] == "1"), count),
                "rework_rate_pct": pct(sum(1 for item in items if int(item["rework_count"]) > 0), count),
                "missing_document_rate_pct": pct(sum(1 for item in items if item["missing_document_flag"] == "1"), count),
                "abandonment_rate_pct": pct(sum(1 for item in items if item["abandoned_flag"] == "1"), count),
                "sla_compliance_pct": pct(sum(1 for item in items if item["sla_breach_flag"] == "0"), count),
                "defects_per_100_applications": round(defects / count * 100, 2) if count else 0.0,
                "quality_audit_pass_pct": pct(sum(1 for item in items if item["quality_audit_pass_flag"] == "1"), count),
                "average_customer_contacts": mean(float(item["customer_contact_count"]) for item in items),
                "recommendation_to_application_conversion_pct": pct(card_match, count),
            }
        )
    return output


def bottleneck_analysis(events: list[dict[str, str]]) -> list[dict[str, Any]]:
    """Calculate stage-level bottleneck rankings."""
    grouped: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
    for event in events:
        scenario = "current" if "-CUR-" in event["application_id"] else "improved"
        grouped[(scenario, event["stage_name"])].append(event)
    output: list[dict[str, Any]] = []
    for (scenario, stage), items in grouped.items():
        waits = [float(item["wait_minutes"]) for item in items]
        processing = [float(item["processing_minutes"]) for item in items]
        output.append(
            {
                "current_state_or_improved": scenario,
                "stage_name": stage,
                "event_count": len(items),
                "average_processing_minutes": mean(processing),
                "average_wait_minutes": mean(waits),
                "total_wait_hours": round(sum(waits) / 60, 2),
                "rework_events": sum(1 for item in items if item["rework_required"] == "1"),
                "defect_events": sum(1 for item in items if item["defect_detected"] == "1"),
            }
        )
    output.sort(key=lambda row: (row["current_state_or_improved"], -float(row["total_wait_hours"])))
    return output


def segmentation(rows: list[dict[str, str]], dimension: str) -> list[dict[str, Any]]:
    """Aggregate key KPIs by scenario and a selected dimension."""
    grouped: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        grouped[(row["current_state_or_improved"], row[dimension])].append(row)
    output: list[dict[str, Any]] = []
    for (scenario, value), items in sorted(grouped.items()):
        count = len(items)
        output.append(
            {
                "dimension": dimension,
                "dimension_value": value,
                "current_state_or_improved": scenario,
                "application_count": count,
                "average_cycle_time_hours": mean(float(item["total_cycle_time_hours"]) for item in items),
                "sla_compliance_pct": pct(sum(1 for item in items if item["sla_breach_flag"] == "0"), count),
                "abandonment_rate_pct": pct(sum(1 for item in items if item["abandoned_flag"] == "1"), count),
                "defect_rate_pct": pct(sum(1 for item in items if item["defect_category"] != "None"), count),
            }
        )
    return output


def driver_analysis(rows: list[dict[str, str]]) -> list[dict[str, Any]]:
    """Create an interpretable driver table for SLA breach and abandonment."""
    current = [row for row in rows if row["current_state_or_improved"] == "current"]
    features = {
        "missing_document_flag": [float(row["missing_document_flag"]) for row in current],
        "manual_review_flag": [float(row["manual_review_flag"]) for row in current],
        "rework_count": [float(row["rework_count"]) for row in current],
        "customer_contact_count": [float(row["customer_contact_count"]) for row in current],
        "total_wait_time_hours": [float(row["total_wait_time_hours"]) for row in current],
        "processing_time_hours": [float(row["processing_time_hours"]) for row in current],
    }
    targets = {
        "sla_breach_flag": [float(row["sla_breach_flag"]) for row in current],
        "abandoned_flag": [float(row["abandoned_flag"]) for row in current],
    }
    output: list[dict[str, Any]] = []
    for target_name, target_values in targets.items():
        for feature_name, feature_values in features.items():
            output.append(
                {
                    "target": target_name,
                    "feature": feature_name,
                    "correlation": pearson(feature_values, target_values),
                    "interpretation": "directional association in synthetic data; not causal proof",
                }
            )
    output.sort(key=lambda row: (row["target"], -abs(float(row["correlation"]))))
    return output


def write_markdown_summary(summary: list[dict[str, Any]], drivers: list[dict[str, Any]]) -> None:
    """Write a generated Markdown summary used by the case-study docs."""
    current = next(row for row in summary if row["current_state_or_improved"] == "current")
    improved = next(row for row in summary if row["current_state_or_improved"] == "improved")
    lines = [
        "# Generated Synthetic Metrics Summary",
        "",
        "These figures are calculated from the local synthetic dataset. They are not production CreditPath results and do not represent real applicants, banks, or customers.",
        "",
        "| Metric | Current synthetic state | Improved simulated state |",
        "|---|---:|---:|",
    ]
    for field in SUMMARY_FIELDS[1:]:
        lines.append(f"| {field.replace('_', ' ').title()} | {current[field]} | {improved[field]} |")
    lines.extend(
        [
            "",
            "## Strongest Current-State Associations",
            "",
            "| Target | Feature | Correlation | Note |",
            "|---|---|---:|---|",
        ]
    )
    for row in drivers[:8]:
        lines.append(f"| {row['target']} | {row['feature']} | {row['correlation']} | {row['interpretation']} |")
    (ROOT / "reports" / "generated-metrics-summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    """Calculate and write KPI outputs."""
    apps = read_csv(ROOT / "data" / "processed" / "application_summary.csv")
    events = read_csv(ROOT / "data" / "processed" / "application_events.csv")
    summary = summarize_applications(apps)
    bottlenecks = bottleneck_analysis(events)
    drivers = driver_analysis(apps)
    segments: list[dict[str, Any]] = []
    for dimension in ["acquisition_channel", "province", "risk_band", "selected_card"]:
        segments.extend(segmentation(apps, dimension))
    write_csv(ROOT / "data" / "processed" / "kpi_summary.csv", summary, SUMMARY_FIELDS)
    write_csv(
        ROOT / "data" / "processed" / "bottleneck_analysis.csv",
        bottlenecks,
        [
            "current_state_or_improved",
            "stage_name",
            "event_count",
            "average_processing_minutes",
            "average_wait_minutes",
            "total_wait_hours",
            "rework_events",
            "defect_events",
        ],
    )
    write_csv(
        ROOT / "data" / "processed" / "segmentation_analysis.csv",
        segments,
        [
            "dimension",
            "dimension_value",
            "current_state_or_improved",
            "application_count",
            "average_cycle_time_hours",
            "sla_compliance_pct",
            "abandonment_rate_pct",
            "defect_rate_pct",
        ],
    )
    write_csv(ROOT / "data" / "processed" / "driver_analysis.csv", drivers, ["target", "feature", "correlation", "interpretation"])
    write_markdown_summary(summary, drivers)
    print("Calculated KPI, bottleneck, segmentation, and driver analysis outputs.")


if __name__ == "__main__":
    main()
