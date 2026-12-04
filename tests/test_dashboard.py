import json
import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest


class DashboardTests(unittest.TestCase):
    def test_edit_zero_and_reset(self):
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py")).run()

        def check(shares, revenues, headline, blended):
            self.assertFalse(app.exception)
            self.assertEqual([app.slider(key=name).value for name in ("Facebook", "Google", "TikTok")], shares)
            pie, bars = [json.loads(chart.proto.spec)["data"][0] for chart in app.get("plotly_chart")]
            self.assertEqual(pie["values"], shares)
            for actual, expected in zip(bars["x"], revenues, strict=True):
                self.assertAlmostEqual(actual, expected)
            summary = next(el.proto.body for el in app.get("html") if 'class="outcomes"' in el.proto.body)
            self.assertIn(headline, summary)
            self.assertIn(blended, summary)

        check([35, 45, 20], [11200, 18450, 4800], "$34,450.00", "3.44×")
        app.slider(key="Google").set_value(100).run()
        check([0, 100, 0], [0, 41000, 0], "$41,000.00", "4.10×")
        app.slider(key="budget").set_value(0).run()
        check([0, 100, 0], [0, 0, 0], "$0.00", "N/A")
        app.button[0].click().run()
        self.assertEqual(app.slider(key="budget").value, 10000)
        check([35, 45, 20], [11200, 18450, 4800], "$34,450.00", "3.44×")
