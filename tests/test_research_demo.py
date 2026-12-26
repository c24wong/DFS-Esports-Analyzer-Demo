from dataclasses import replace
from datetime import timedelta
import unittest

from src.research_demo import evaluate, summarize, synthetic_study, validate_and_pair


class ResearchDemoTests(unittest.TestCase):
    def setUp(self):
        self.forecasts, self.outcomes = synthetic_study(events=4)

    def test_all_markets_scored_for_both_models(self):
        result, _ = evaluate(self.forecasts, self.outcomes)
        self.assertEqual(result["baseline"]["overall"]["forecasts"], 8)
        self.assertEqual(result["candidate"]["overall"]["forecasts"], 8)

    def test_duplicate_is_rejected(self):
        with self.assertRaises(ValueError):
            validate_and_pair(self.forecasts + [self.forecasts[0]], self.outcomes)

    def test_late_forecast_is_rejected(self):
        f = self.forecasts[0]
        late = replace(f, captured_at=f.starts_at + timedelta(seconds=1))
        with self.assertRaises(ValueError):
            validate_and_pair([late, *self.forecasts[1:]], self.outcomes)

    def test_mismatched_prices_are_rejected(self):
        f = replace(self.forecasts[0], price=self.forecasts[0].price + 0.01)
        with self.assertRaises(ValueError):
            validate_and_pair([f, *self.forecasts[1:]], self.outcomes)

    def test_missing_model_or_outcome_is_rejected(self):
        with self.assertRaises(ValueError):
            validate_and_pair(self.forecasts[1:], self.outcomes)
        with self.assertRaises(ValueError):
            validate_and_pair(self.forecasts, self.outcomes[1:])

    def test_fee_adjusted_return_and_all_forecasts_scored(self):
        f = replace(self.forecasts[0], probability=0.8, price=0.6, fee=0.02)
        no_signal = replace(f, probability=0.61)
        s = summarize([(f, 1), (no_signal, 0)])
        self.assertEqual(s["forecasts"], 2)
        self.assertEqual(s["signals"], 1)
        self.assertAlmostEqual(s["net"], 0.38)
        self.assertAlmostEqual(s["roi"], 0.38 / 0.62)
        self.assertAlmostEqual(s["brier"], ((0.8 - 1)**2 + 0.61**2) / 2)

    def test_no_signals_has_no_roi(self):
        f = replace(self.forecasts[0], probability=0.1, price=0.6)
        s = summarize([(f, 0)])
        self.assertIsNone(s["roi"])
        self.assertIsNone(s["hit_rate"])

    def test_deterministic_result(self):
        self.assertEqual(evaluate(self.forecasts, self.outcomes),
                         evaluate(*synthetic_study(events=4)))


if __name__ == "__main__":
    unittest.main()
