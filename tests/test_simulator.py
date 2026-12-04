import unittest

from simulator import DEFAULT_MIX, ROAS, compare, rebalance, simulate


class SimulatorTests(unittest.TestCase):
    def test_scenario_differences(self):
        current = simulate(10_000, DEFAULT_MIX)
        proposed = simulate(10_000, rebalance(DEFAULT_MIX, "Google", 100))
        delta = compare(current, proposed)
        self.assertEqual(delta.spend, {"Facebook": -3500, "Google": 5500, "TikTok": -2000})
        self.assertEqual(delta.revenue, 6550)
        self.assertAlmostEqual(delta.blended, 0.655)
        self.assertAlmostEqual(compare(proposed, current).blended, -0.655)
        self.assertEqual(compare(current, current).revenue, 0)
        zero = simulate(0, DEFAULT_MIX)
        self.assertIsNone(compare(zero, zero).blended)

    def test_default_scenario(self):
        spend, revenue, total, blended = simulate(10_000, DEFAULT_MIX)
        self.assertEqual(spend, {"Facebook": 3500, "Google": 4500, "TikTok": 2000})
        self.assertEqual(revenue, {"Facebook": 11200, "Google": 18450, "TikTok": 4800})
        self.assertEqual(total, 34450)
        self.assertAlmostEqual(blended, 3.445)

    def test_zero_budget(self):
        _, revenue, total, blended = simulate(0, DEFAULT_MIX)
        self.assertEqual(sum(revenue.values()), 0)
        self.assertEqual(total, 0)
        self.assertIsNone(blended)

    def test_rebalance(self):
        for channel in ROAS:
            exclusive = rebalance(DEFAULT_MIX, channel, 100)
            self.assertAlmostEqual(simulate(10000, exclusive)[3], ROAS[channel])
            for old in (DEFAULT_MIX, exclusive):
                for value in range(101):
                    mix = rebalance(old, channel, value)
                    self.assertEqual(mix[channel], value)
                    self.assertEqual(sum(mix.values()), 100)
                    self.assertGreaterEqual(min(mix.values()), 0)
        self.assertEqual(rebalance(DEFAULT_MIX, "Google", 45), DEFAULT_MIX)

    def test_proportional_split_and_odd_remainder(self):
        original = DEFAULT_MIX.copy()
        self.assertEqual(rebalance(original, "Google", 20),
                         {"Facebook": 51, "Google": 20, "TikTok": 29})
        self.assertEqual(original, DEFAULT_MIX)
        exclusive = {"Facebook": 0, "Google": 100, "TikTok": 0}
        self.assertEqual(rebalance(exclusive, "Google", 1),
                         {"Facebook": 49, "Google": 1, "TikTok": 50})

    def test_every_whole_percent_mix_at_max_budget(self):
        for facebook in range(101):
            for google in range(101 - facebook):
                tiktok = 100 - facebook - google
                shares = {"Facebook": facebook, "Google": google, "TikTok": tiktok}
                spend, revenue, total, blended = simulate(100_000, shares)
                weighted_rate = (32 * facebook + 41 * google + 24 * tiktok) / 1000
                self.assertEqual(sum(spend.values()), 100_000)
                self.assertAlmostEqual(sum(revenue.values()), 100_000 * weighted_rate)
                self.assertAlmostEqual(total, 100_000 * weighted_rate)
                self.assertAlmostEqual(blended, weighted_rate)

    def test_invalid_budgets(self):
        for budget in (-1, float("nan"), float("inf"), float("-inf"), True, "100"):
            with self.subTest(budget=budget), self.assertRaises(ValueError):
                simulate(budget, DEFAULT_MIX)

    def test_invalid_allocations(self):
        for mix in (
            {"Facebook": 50, "Google": 50}, {**DEFAULT_MIX, "Other": 0},
            {**DEFAULT_MIX, "TikTok": 21}, {"Facebook": -1, "Google": 50, "TikTok": 51},
            {"Facebook": True, "Google": 50, "TikTok": 49},
            {"Facebook": 49.5, "Google": 50, "TikTok": 0.5},
        ):
            with self.subTest(mix=mix):
                with self.assertRaises(ValueError):
                    simulate(100, mix)
                with self.assertRaises(ValueError):
                    rebalance(mix, "Google", 50)

    def test_invalid_slider_update(self):
        for channel, share in (("Other", 50), ("Google", -1), ("Google", 101),
                               ("TikTok", False), ("Facebook", 22.2)):
            with self.subTest(channel=channel, share=share), self.assertRaises(ValueError):
                rebalance(DEFAULT_MIX, channel, share)
