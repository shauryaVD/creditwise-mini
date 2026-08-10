"""Tests for improvement comparison logic."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from calculate_metrics import summarize_applications  # noqa: E402
from generate_data import generate_dataset  # noqa: E402
from simulate_improvements import build_comparison  # noqa: E402


class SimulationTests(unittest.TestCase):
    def test_comparison_uses_summary_rows(self) -> None:
        apps, _ = generate_dataset(200, 4242)
        summary = [{key: str(value) for key, value in row.items()} for row in summarize_applications(apps)]
        comparison = build_comparison(summary)
        self.assertGreater(len(comparison), 5)
        self.assertIn("simulation_assumption", comparison[0])


if __name__ == "__main__":
    unittest.main()
