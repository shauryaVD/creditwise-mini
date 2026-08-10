"""Tests for KPI calculations."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from calculate_metrics import bottleneck_analysis, driver_analysis, summarize_applications  # noqa: E402
from generate_data import generate_dataset  # noqa: E402


class MetricsTests(unittest.TestCase):
    def test_summary_contains_expected_scenarios(self) -> None:
        apps, events = generate_dataset(200, 4242)
        summary = summarize_applications(apps)
        self.assertEqual([row["current_state_or_improved"] for row in summary], ["current", "improved"])
        self.assertGreater(summary[0]["application_count"], 0)
        self.assertGreater(len(bottleneck_analysis(events)), 0)

    def test_driver_analysis_is_directional(self) -> None:
        apps, _ = generate_dataset(200, 4242)
        drivers = driver_analysis(apps)
        self.assertTrue(all("not causal proof" in row["interpretation"] for row in drivers))


if __name__ == "__main__":
    unittest.main()
