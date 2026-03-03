"""Unit tests for src.recommendations."""

import unittest

from src.recommendations import recommend_action


class TestRecommendActionKeys(unittest.TestCase):
    """Output structure: required keys exist."""

    def test_has_required_keys(self) -> None:
        result = recommend_action(2.0, 2.0, 10.0, 12.0)
        self.assertIn("status", result)
        self.assertIn("recommendation", result)
        self.assertIn("explanation", result)
        self.assertIn("suggested_next_levers", result)
        self.assertIn("guardrails", result)
        self.assertIsInstance(result["explanation"], list)
        self.assertIsInstance(result["suggested_next_levers"], list)
        self.assertIsInstance(result["guardrails"], list)


class TestRecommendActionOnTrack(unittest.TestCase):
    """ON_TRACK when current_roas >= target_roas."""

    def test_equals_target(self) -> None:
        result = recommend_action(
            current_roas=2.0, target_roas=2.0, current_cpc=15.0, break_even_cpc=20.0
        )
        self.assertEqual(result["status"], "ON_TRACK")
        self.assertIn("Scale", result["recommendation"])

    def test_above_target(self) -> None:
        result = recommend_action(
            current_roas=3.0, target_roas=2.0, current_cpc=10.0, break_even_cpc=20.0
        )
        self.assertEqual(result["status"], "ON_TRACK")


class TestRecommendActionBorderline(unittest.TestCase):
    """BORDERLINE when within 10% below target."""

    def test_just_below_target(self) -> None:
        # target 2.0, threshold 1.8; 1.85 is in (1.8, 2.0)
        result = recommend_action(
            current_roas=1.85, target_roas=2.0, current_cpc=18.0, break_even_cpc=16.0
        )
        self.assertEqual(result["status"], "BORDERLINE")
        self.assertIn("Hold", result["recommendation"])

    def test_at_threshold_is_borderline(self) -> None:
        result = recommend_action(
            current_roas=1.8, target_roas=2.0, current_cpc=18.0, break_even_cpc=16.0
        )
        self.assertEqual(result["status"], "BORDERLINE")


class TestRecommendActionOffTrack(unittest.TestCase):
    """OFF_TRACK when clearly below target."""

    def test_clearly_below_target(self) -> None:
        result = recommend_action(
            current_roas=1.0, target_roas=2.0, current_cpc=25.0, break_even_cpc=15.0
        )
        self.assertEqual(result["status"], "OFF_TRACK")
        self.assertTrue(
            "Reduce" in result["recommendation"] or "pause" in result["recommendation"].lower()
        )

    def test_just_under_threshold_is_off_track(self) -> None:
        result = recommend_action(
            current_roas=1.79, target_roas=2.0, current_cpc=18.0, break_even_cpc=16.0
        )
        self.assertEqual(result["status"], "OFF_TRACK")


if __name__ == "__main__":
    unittest.main()
