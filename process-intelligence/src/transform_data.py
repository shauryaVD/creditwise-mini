"""Transform raw synthetic data into processed and Tableau-ready CSV files."""

from __future__ import annotations

from collections import Counter, defaultdict
from datetime import timedelta
from typing import Any

from generate_data import APP_FIELDS, EVENT_FIELDS
from shared import ROOT, ensure_directories, mean, parse_dt, pct, read_csv, write_csv


DAILY_FIELDS = [
    "metric_date",
    "current_state_or_improved",
    "application_count",
    "average_cycle_time_hours",
    "median_cycle_time_hours",
    "sla_compliance_pct",
    "first_pass_yield_pct",
    "abandonment_rate_pct",
]

WEEKLY_FIELDS = DAILY_FIELDS.copy()
WEEKLY_FIELDS[0] = "week_start_date"


def median(values: list[float]) -> float:
    """Return a rounded median with empty-input safety."""
    if not values:
        return 0.0
    ordered = sorted(values)
    midpoint = len(ordered) // 2
    if len(ordered) % 2:
        return round(ordered[midpoint], 2)
    return round((ordered[midpoint - 1] + ordered[midpoint]) / 2, 2)


def aggregate_period(rows: list[dict[str, str]], grain: str) -> list[dict[str, Any]]:
    """Aggregate rows by day or ISO week and scenario."""
    groups: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        created = parse_dt(row["application_created_at"])
        if grain == "daily":
            key_date = created.date().isoformat()
        else:
            key_date = (created.date() - timedelta(days=created.weekday())).isoformat()
        groups[(key_date, row["current_state_or_improved"])].append(row)
    output: list[dict[str, Any]] = []
    date_field = "metric_date" if grain == "daily" else "week_start_date"
    for (period, scenario), items in sorted(groups.items()):
        count = len(items)
        cycles = [float(item["total_cycle_time_hours"]) for item in items]
        output.append(
            {
                date_field: period,
                "current_state_or_improved": scenario,
                "application_count": count,
                "average_cycle_time_hours": mean(cycles),
                "median_cycle_time_hours": median(cycles),
                "sla_compliance_pct": pct(sum(1 for item in items if item["sla_breach_flag"] == "0"), count),
                "first_pass_yield_pct": pct(sum(1 for item in items if item["first_pass_flag"] == "1"), count),
                "abandonment_rate_pct": pct(sum(1 for item in items if item["abandoned_flag"] == "1"), count),
            }
        )
    return output


def defect_pareto(rows: list[dict[str, str]]) -> list[dict[str, Any]]:
    """Build a defect Pareto table by scenario."""
    grouped: dict[str, Counter[str]] = defaultdict(Counter)
    for row in rows:
        if row["defect_category"] != "None":
            grouped[row["current_state_or_improved"]][row["defect_category"]] += 1
    output: list[dict[str, Any]] = []
    for scenario, counter in grouped.items():
        total = sum(counter.values())
        cumulative = 0
        for defect, count in counter.most_common():
            cumulative += count
            output.append(
                {
                    "current_state_or_improved": scenario,
                    "defect_category": defect,
                    "defect_count": count,
                    "defect_pct": pct(count, total),
                    "cumulative_pct": pct(cumulative, total),
                }
            )
    return output


def queue_monitoring(events: list[dict[str, str]]) -> list[dict[str, Any]]:
    """Summarize queue wait by stage and scenario inferred from application id."""
    grouped: dict[tuple[str, str], list[float]] = defaultdict(list)
    for event in events:
        scenario = "current" if "-CUR-" in event["application_id"] else "improved"
        grouped[(scenario, event["stage_name"])].append(float(event["wait_minutes"]) / 60)
    output: list[dict[str, Any]] = []
    for (scenario, stage), waits in sorted(grouped.items()):
        output.append(
            {
                "current_state_or_improved": scenario,
                "stage_name": stage,
                "event_count": len(waits),
                "average_wait_hours": mean(waits),
                "p90_wait_hours": sorted(waits)[int(0.9 * (len(waits) - 1))],
                "queue_alert_flag": int(mean(waits) > 48),
            }
        )
    return output


def metric_targets() -> list[dict[str, Any]]:
    """Return Tableau-friendly metric target rows."""
    return [
        {"metric_name": "Cycle time SLA", "target_value": 72, "unit": "hours", "direction": "lower_is_better"},
        {"metric_name": "First-pass yield", "target_value": 82, "unit": "percent", "direction": "higher_is_better"},
        {"metric_name": "SLA compliance", "target_value": 90, "unit": "percent", "direction": "higher_is_better"},
        {"metric_name": "Abandonment rate", "target_value": 8, "unit": "percent", "direction": "lower_is_better"},
        {"metric_name": "Quality audit pass", "target_value": 95, "unit": "percent", "direction": "higher_is_better"},
    ]


def data_dictionary() -> list[dict[str, str]]:
    """Return concise data dictionary rows for Tableau users."""
    descriptions = {
        "application_id": "Synthetic unique application identifier.",
        "current_state_or_improved": "Scenario label: current baseline or simulated improved process.",
        "total_cycle_time_hours": "Elapsed hours from application creation to notification event completion.",
        "total_wait_time_hours": "Total non-touch queue and waiting time across process events.",
        "first_pass_flag": "1 when the synthetic application completed without missing information, defects, or rework.",
        "sla_breach_flag": "1 when cycle time exceeded the configured 72-hour service target.",
        "defect_category": "Synthetic dominant process defect category, or None.",
    }
    return [{"field_name": field, "description": descriptions.get(field, "See README metric definitions.")} for field in APP_FIELDS]


def main() -> None:
    """Create processed and Tableau-ready CSV files."""
    ensure_directories()
    apps = read_csv(ROOT / "data" / "raw" / "applications.csv")
    events = read_csv(ROOT / "data" / "raw" / "application_events.csv")
    write_csv(ROOT / "data" / "processed" / "application_summary.csv", apps, APP_FIELDS)
    write_csv(ROOT / "data" / "processed" / "application_events.csv", events, EVENT_FIELDS)
    write_csv(ROOT / "data" / "tableau" / "application_summary.csv", apps, APP_FIELDS)
    write_csv(ROOT / "data" / "tableau" / "application_events.csv", events, EVENT_FIELDS)
    write_csv(ROOT / "data" / "tableau" / "daily_process_metrics.csv", aggregate_period(apps, "daily"), DAILY_FIELDS)
    write_csv(ROOT / "data" / "tableau" / "weekly_process_metrics.csv", aggregate_period(apps, "weekly"), WEEKLY_FIELDS)
    write_csv(
        ROOT / "data" / "tableau" / "defect_pareto.csv",
        defect_pareto(apps),
        ["current_state_or_improved", "defect_category", "defect_count", "defect_pct", "cumulative_pct"],
    )
    write_csv(
        ROOT / "data" / "tableau" / "queue_monitoring.csv",
        queue_monitoring(events),
        ["current_state_or_improved", "stage_name", "event_count", "average_wait_hours", "p90_wait_hours", "queue_alert_flag"],
    )
    write_csv(ROOT / "data" / "tableau" / "metric_targets.csv", metric_targets(), ["metric_name", "target_value", "unit", "direction"])
    write_csv(ROOT / "data" / "tableau" / "data_dictionary.csv", data_dictionary(), ["field_name", "description"])
    print("Created processed and Tableau-ready CSV files.")


if __name__ == "__main__":
    main()
