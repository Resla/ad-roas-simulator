"""Unit tests for src.roas."""

import unittest

from src.roas import break_even_cpc, roas_from_observed, simulate_funnel


class TestBreakEvenCpc(unittest.TestCase):
    """Known-value checks for break_even_cpc."""

    def test_known_value(self) -> None:
        # ROAS = (CVR * AOV) / CPC  =>  CPC = (CVR * AOV) / target_roas
        # CVR=0.04, AOV=1000, target_roas=2  =>  break_even_cpc = 20
        self.assertAlmostEqual(
            break_even_cpc(0.04, 1000.0, 2.0),
            20.0,
            places=5,
        )

    def test_target_roas_zero_returns_zero(self) -> None:
        self.assertEqual(break_even_cpc(0.1, 500.0, 0.0), 0.0)


class TestSimulateFunnel(unittest.TestCase):
    """ROAS formula and basic behavior."""

    def test_roas_matches_formula(self) -> None:
        # ROAS = (CVR * AOV) / CPC for any impressions/CTR (clicks cancel)
        result = simulate_funnel(
            impressions=100_000,
            ctr=0.02,
            conversion_rate=0.05,
            aov=2000.0,
            cpc=25.0,
        )
        expected_roas = (0.05 * 2000.0) / 25.0  # 4.0
        self.assertAlmostEqual(result["roas"], expected_roas, places=5)
        self.assertGreater(result["cost"], 0)
        self.assertGreater(result["revenue"], 0)

    def test_zero_cpc_roas_is_zero(self) -> None:
        result = simulate_funnel(
            impressions=1000, ctr=0.01, conversion_rate=0.03, aov=100.0, cpc=0.0
        )
        self.assertEqual(result["roas"], 0.0)
        self.assertEqual(result["cost"], 0.0)


class TestRoasFromObserved(unittest.TestCase):
    """Observed ROAS and edge cases."""

    def test_roas_calculation(self) -> None:
        result = roas_from_observed(
            clicks=1000.0, orders=30.0, aov=500.0, spend=15_000.0
        )
        self.assertEqual(result["revenue"], 30.0 * 500.0)
        self.assertEqual(result["cost"], 15_000.0)
        self.assertAlmostEqual(result["roas"], (30 * 500) / 15_000, places=5)

    def test_zero_spend_roas_zero(self) -> None:
        result = roas_from_observed(100.0, 5.0, 200.0, 0.0)
        self.assertEqual(result["roas"], 0.0)


class TestInputValidation(unittest.TestCase):
    """Negative values and invalid rates raise ValueError."""

    def test_simulate_funnel_negative_impressions(self) -> None:
        with self.assertRaises(ValueError) as ctx:
            simulate_funnel(-1, 0.02, 0.04, 100.0, 5.0)
        self.assertIn("non-negative", str(ctx.exception).lower())

    def test_simulate_funnel_ctr_above_one(self) -> None:
        with self.assertRaises(ValueError) as ctx:
            simulate_funnel(1000, 1.5, 0.04, 100.0, 5.0)
        self.assertIn("0 and 1", str(ctx.exception))

    def test_simulate_funnel_negative_cpc(self) -> None:
        with self.assertRaises(ValueError):
            simulate_funnel(1000, 0.02, 0.04, 100.0, -1.0)

    def test_roas_from_observed_negative_spend(self) -> None:
        with self.assertRaises(ValueError):
            roas_from_observed(100.0, 10.0, 50.0, -100.0)

    def test_break_even_cpc_cvr_above_one(self) -> None:
        with self.assertRaises(ValueError):
            break_even_cpc(1.5, 100.0, 2.0)

    def test_break_even_cpc_negative_aov(self) -> None:
        with self.assertRaises(ValueError):
            break_even_cpc(0.05, -100.0, 2.0)


if __name__ == "__main__":
    unittest.main()
