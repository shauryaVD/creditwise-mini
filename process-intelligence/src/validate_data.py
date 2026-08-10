"""Validate generated synthetic CreditPath process data."""

from __future__ import annotations

from collections import Counter
import os
from pathlib import Path

from generate_data import APP_FIELDS, EVENT_FIELDS
from shared import ROOT, load_config, parse_dt, read_csv


def validate_applications(rows: list[dict[str, str]], minimum_rows: int) -> list[str]:
    """Return validation errors for application-level rows."""
    errors: list[str] = []
    if len(rows) < minimum_rows:
        errors.append(f"Expected at least {minimum_rows} application rows, found {len(rows)}.")
    missing = [field for field in APP_FIELDS if field not in rows[0]] if rows else APP_FIELDS
    if missing:
        errors.append(f"Application file missing fields: {', '.join(missing)}")
    scenarios = Counter(row["current_state_or_improved"] for row in rows)
    if set(scenarios) != {"current", "improved"}:
        errors.append(f"Expected current and improved scenarios, found {dict(scenarios)}.")
    dates = [parse_dt(row["application_created_at"]) for row in rows]
    if (max(dates) - min(dates)).days < 364:
        errors.append("Applications do not cover at least 12 months.")
    for row in rows[:1000]:
        cycle = float(row["total_cycle_time_hours"])
        wait = float(row["total_wait_time_hours"])
        processing = float(row["processing_time_hours"])
        if cycle <= 0 or wait < 0 or processing <= 0:
            errors.append(f"Invalid duration for {row['application_id']}.")
            break
        if int(row["rework_count"]) < 0:
            errors.append(f"Negative rework for {row['application_id']}.")
            break
    return errors


def validate_events(rows: list[dict[str, str]], application_ids: set[str]) -> list[str]:
    """Return validation errors for event-level rows."""
    errors: list[str] = []
    missing = [field for field in EVENT_FIELDS if field not in rows[0]] if rows else EVENT_FIELDS
    if missing:
        errors.append(f"Event file missing fields: {', '.join(missing)}")
    orphan_count = sum(1 for row in rows if row["application_id"] not in application_ids)
    if orphan_count:
        errors.append(f"Found {orphan_count} events without matching applications.")
    stage_counts = Counter(row["application_id"] for row in rows)
    low_stage_apps = [app_id for app_id, count in stage_counts.items() if count < 9]
    if low_stage_apps:
        errors.append(f"Found {len(low_stage_apps)} applications with too few process stages.")
    for row in rows[:1000]:
        if parse_dt(row["event_end_at"]) < parse_dt(row["event_start_at"]):
            errors.append(f"Event ends before start: {row['event_id']}.")
            break
    return errors


def validate_files(root: Path = ROOT) -> list[str]:
    """Validate raw files and return a list of errors."""
    config = load_config()
    minimum_rows = int(os.environ.get("CREDITPATH_PI_APPLICATIONS", config["project"]["default_application_count"]))
    apps = read_csv(root / "data" / "raw" / "applications.csv")
    events = read_csv(root / "data" / "raw" / "application_events.csv")
    errors = validate_applications(apps, minimum_rows)
    errors.extend(validate_events(events, {row["application_id"] for row in apps}))
    return errors


def main() -> None:
    """Validate data and raise a non-zero exit code on failure."""
    errors = validate_files()
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        raise SystemExit(1)
    print("Synthetic process data validation passed.")


if __name__ == "__main__":
    main()
