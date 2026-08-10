"""Tests for Tableau transformation helpers."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from generate_data import generate_dataset  # noqa: E402
from transform_data import aggregate_period, defect_pareto, queue_monitoring  # noqa: E402


class TransformationTests(unittest.TestCase):
    def test_daily_and_weekly_metrics_are_created(self) -> None:
        apps, _ = generate_dataset(200, 4242)
        self.assertGreater(len(aggregate_period(apps, "daily")), 0)
        self.assertGreater(len(aggregate_period(apps, "weekly")), 0)

    def test_pareto_and_queue_tables_have_rows(self) -> None:
        apps, events = generate_dataset(200, 4242)
        self.assertGreater(len(defect_pareto(apps)), 0)
        self.assertGreater(len(queue_monitoring(events)), 0)


if __name__ == "__main__":
    unittest.main()
