"""Tests for deterministic synthetic data generation."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from generate_data import generate_dataset  # noqa: E402


class DataGenerationTests(unittest.TestCase):
    def test_generates_current_and_improved_rows(self) -> None:
        apps, events = generate_dataset(100, 4242)
        self.assertEqual(len(apps), 100)
        self.assertGreater(len(events), 900)
        self.assertEqual({row["current_state_or_improved"] for row in apps}, {"current", "improved"})

    def test_generation_is_deterministic(self) -> None:
        first_apps, first_events = generate_dataset(20, 7)
        second_apps, second_events = generate_dataset(20, 7)
        self.assertEqual(first_apps[0], second_apps[0])
        self.assertEqual(first_events[0], second_events[0])


if __name__ == "__main__":
    unittest.main()
