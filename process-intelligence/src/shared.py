"""Shared utilities for the CreditPath process-intelligence pipeline."""

from __future__ import annotations

import csv
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable


ROOT = Path(os.environ.get("PROCESS_INTELLIGENCE_ROOT", Path(__file__).resolve().parents[1]))
DATE_FORMAT = "%Y-%m-%dT%H:%M:%S"


def ensure_directories() -> None:
    """Create the local output directories used by the pipeline."""
    for relative in [
        "data/raw",
        "data/processed",
        "data/tableau",
        "tableau/dashboard-preview",
        "reports",
    ]:
        (ROOT / relative).mkdir(parents=True, exist_ok=True)


def parse_value(value: str) -> Any:
    """Parse the small scalar subset used by config/metrics.yaml."""
    value = value.strip()
    if value.lower() in {"true", "false"}:
        return value.lower() == "true"
    try:
        if "." in value:
            return float(value)
        return int(value)
    except ValueError:
        return value


def load_config() -> dict[str, Any]:
    """Load a tiny two-level YAML config without external dependencies."""
    config: dict[str, Any] = {}
    current: str | None = None
    for raw_line in (ROOT / "config" / "metrics.yaml").read_text(encoding="utf-8").splitlines():
        line = raw_line.rstrip()
        if not line or line.lstrip().startswith("#"):
            continue
        if not line.startswith(" ") and line.endswith(":"):
            current = line[:-1]
            config[current] = {}
            continue
        if current and ":" in line:
            key, value = line.strip().split(":", 1)
            config[current][key] = parse_value(value)
    return config


def write_csv(path: Path, rows: Iterable[dict[str, Any]], fieldnames: list[str]) -> int:
    """Write dictionaries to CSV and return the row count."""
    path.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
            count += 1
    return count


def read_csv(path: Path) -> list[dict[str, str]]:
    """Read a CSV file into dictionaries."""
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def parse_dt(value: str) -> datetime:
    """Parse the pipeline timestamp format."""
    return datetime.strptime(value, DATE_FORMAT)


def pct(numerator: float, denominator: float) -> float:
    """Return a rounded percentage with zero-division safety."""
    return round((numerator / denominator) * 100, 2) if denominator else 0.0


def mean(values: Iterable[float]) -> float:
    """Return a rounded arithmetic mean with empty-input safety."""
    items = list(values)
    return round(sum(items) / len(items), 2) if items else 0.0
