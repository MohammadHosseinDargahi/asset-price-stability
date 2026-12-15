"""Tests for src/simulate.py (stdlib unittest, no extra dependencies).

Run from the repository root:
    python -m unittest discover -s tests -v
"""

import importlib.util
import unittest
from pathlib import Path

import numpy as np

SPEC = importlib.util.spec_from_file_location(
    "simulate", Path(__file__).resolve().parents[1] / "src" / "simulate.py"
)
simulate = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(simulate)


class TestSimulate(unittest.TestCase):
    def test_recurrence_known_values(self):
        # (beta1, beta2) = (0.5, 0.4): y = 1, 1.2, 0.68, 0.132, ... (report Table 2)
        y = simulate.simulate(0.5, 0.4)
        np.testing.assert_allclose(y[:3], [1.0, 1.2, 0.68], rtol=1e-12)
        self.assertAlmostEqual(y[3], 0.132, places=12)

    def test_stable_and_unstable_scenarios(self):
        # A and B decay to ~0 by t=50; C and D diverge (report Table 3).
        self.assertLess(abs(simulate.simulate(*simulate.SCENARIOS["A"])[50]), 1e-10)
        self.assertLess(abs(simulate.simulate(*simulate.SCENARIOS["B"])[50]), 0.01)
        self.assertGreater(abs(simulate.simulate(*simulate.SCENARIOS["C"])[50]), 1.0)
        self.assertGreater(simulate.simulate(*simulate.SCENARIOS["D"])[50], 1000.0)

    def test_market_d_crosses_80_at_period_23(self):
        price_d = simulate.FUNDAMENTAL_PRICE + simulate.simulate(
            *simulate.SCENARIOS["D"]
        )
        self.assertEqual(int(np.flatnonzero(price_d > 80.0)[0]), 23)

    def test_multipliers_and_long_run(self):
        m_a = simulate.multipliers(*simulate.SCENARIOS["A"])
        self.assertEqual(m_a[0], 1.0)
        self.assertAlmostEqual(m_a[1], 0.7, places=12)
        # Long-run multiplier 1 / (1 - beta1) = 2 for both stable markets.
        self.assertAlmostEqual(m_a.sum(), 2.0, places=6)
        m_b = simulate.multipliers(*simulate.SCENARIOS["B"])
        self.assertAlmostEqual(m_b.sum(), 1.990157064, places=6)

    def test_characteristic_roots(self):
        roots_a = simulate.roots(*simulate.SCENARIOS["A"])
        self.assertAlmostEqual(max(abs(roots_a)), 0.4472136, places=6)


if __name__ == "__main__":
    unittest.main()
