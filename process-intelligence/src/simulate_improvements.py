"""Summarize simulated improvement deltas from generated current/improved data."""

from __future__ import annotations

from typing import Any

from calculate_metrics import SUMMARY_FIELDS
from shared import ROOT, read_csv, write_csv


def build_comparison(summary_rows: list[dict[str, str]]) -> list[dict[str, Any]]:
    """Build current-versus-improved metric comparisons."""
    current = next(row for row in summary_rows if row["current_state_or_improved"] == "current")
    improved = next(row for row in summary_rows if row["current_state_or_improved"] == "improved")
    output: list[dict[str, Any]] = []
    for metric in SUMMARY_FIELDS[2:]:
        current_value = float(current[metric])
        improved_value = float(improved[metric])
        absolute_delta = round(improved_value - current_value, 2)
        relative_delta = round((absolute_delta / current_value) * 100, 2) if current_value else 0.0
        output.append(
            {
                "metric_name": metric,
                "current_value": current_value,
                "improved_value": improved_value,
                "absolute_delta": absolute_delta,
                "relative_delta_pct": relative_delta,
                "simulation_assumption": assumption_for(metric),
            }
        )
    return output


def assumption_for(metric: str) -> str:
    """Return the modeled process-change assumption behind a metric."""
    if "cycle_time" in metric or "wait_time" in metric or "sla" in metric:
        return "Rules-based routing, queue prioritization, and SLA alerts reduce waiting time."
    if "first_pass" in metric or "missing_document" in metric or "rework" in metric:
        return "Upfront completeness checks and standardized data-entry requirements reduce defects."
    if "manual_review" in metric:
        return "Risk-based routing sends fewer low-risk applications to manual review."
    if "quality" in metric or "defect" in metric:
        return "Review checklists and closure QA reduce preventable quality failures."
    if "abandonment" in metric or "contacts" in metric:
        return "Status notifications and missing-document prompts reduce customer friction."
    return "Modeled from the generated synthetic current and improved cohorts."


def main() -> None:
    """Write improvement comparison output."""
    summary = read_csv(ROOT / "data" / "processed" / "kpi_summary.csv")
    comparison = build_comparison(summary)
    write_csv(
        ROOT / "data" / "processed" / "improvement_comparison.csv",
        comparison,
        ["metric_name", "current_value", "improved_value", "absolute_delta", "relative_delta_pct", "simulation_assumption"],
    )
    print("Calculated simulated improvement comparison.")


if __name__ == "__main__":
    main()
