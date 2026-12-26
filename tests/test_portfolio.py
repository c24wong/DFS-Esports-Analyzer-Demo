import unittest

from src.portfolio import build_edge_rows, demo_inputs, market_key, normalize_quote


class PortfolioTests(unittest.TestCase):
    def setUp(self):
        self.quotes, self.forecasts = demo_inputs()

    def test_six_markets_and_twelve_quotes_across_two_sports(self):
        rows = build_edge_rows(self.quotes, self.forecasts)
        self.assertEqual(len(rows), 12)
        self.assertEqual(len({market_key(row) for row in rows}), 6)
        self.assertEqual({row["sport"] for row in rows}, {"NBA", "Valorant"})

    def test_aliases_share_identity_and_forecast_not_price(self):
        a, b = build_edge_rows(self.quotes, self.forecasts)[:2]
        self.assertEqual(market_key(a), market_key(b))
        self.assertEqual(a["projected_probability"], b["projected_probability"])
        self.assertNotEqual(a["price"], b["price"])
        self.assertAlmostEqual(a["probability_gap"], .61 - .55 - .02)

    def test_under_probability_is_complement_and_stat_gap_is_directional(self):
        rows = build_edge_rows(self.quotes, self.forecasts)
        row = rows[2]
        self.assertEqual(row["side"], "under")
        self.assertAlmostEqual(row["projected_probability"], .58)
        self.assertAlmostEqual(row["stat_gap"], .6)

    def test_invalid_timestamp_and_fee_are_rejected(self):
        with self.assertRaises(ValueError):
            normalize_quote({**self.quotes[0], "captured_at": "2026-01-01T20:00:00+00:00"})
        with self.assertRaises(ValueError):
            normalize_quote({**self.quotes[0], "fee": .99})

    def test_no_cross_line_or_cross_scope_join(self):
        with self.assertRaises(ValueError):
            build_edge_rows([{**self.quotes[0], "line": 25.5}], self.forecasts)
        with self.assertRaises(ValueError):
            build_edge_rows([{**self.quotes[-1], "scope": "maps_1_2"}], self.forecasts)

    def test_duplicate_source_rejected(self):
        with self.assertRaises(ValueError):
            build_edge_rows(self.quotes + [self.quotes[0]], self.forecasts)

    def test_missing_and_duplicate_forecasts_rejected(self):
        with self.assertRaises(ValueError):
            build_edge_rows(self.quotes, self.forecasts[1:])
        with self.assertRaises(ValueError):
            build_edge_rows(self.quotes, self.forecasts + [self.forecasts[0]])

    def test_stat_gap_is_not_probability_gap(self):
        row = build_edge_rows(self.quotes, self.forecasts)[0]
        self.assertAlmostEqual(row["stat_gap"], 1.7)
        self.assertAlmostEqual(row["probability_gap"], .04)
        self.assertAlmostEqual(row["expected_net_per_contract"], .04)


if __name__ == "__main__":
    unittest.main()
