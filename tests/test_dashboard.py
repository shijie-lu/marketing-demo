import json
import re
import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest


class DashboardTests(unittest.TestCase):
    def test_compare_allocations(self):
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py")).run()

        def row(label):
            self.assertFalse(app.exception)
            body = next(el.proto.body for el in app.get("html") if 'aria-label="Scenario comparison"' in el.proto.body)
            cells = body.split(label + "</th>", 1)[1].split("</tr>", 1)[0]
            return re.findall(r"<td>(.*?)</td>", cells)

        app.slider(key="TikTok").set_value(100).run()
        app.toggle(key="comparing").set_value(True).run()
        self.assertEqual(app.slider(key="proposed_TikTok").value, 100)
        self.assertEqual(row("Estimated revenue"), ["$24,000.00", "$24,000.00", "$0.00"])
        app.slider(key="proposed_Google").set_value(100).run()
        self.assertEqual(row("Estimated revenue"), ["$24,000.00", "$41,000.00", "+$17,000.00"])
        self.assertEqual(row("Blended ROAS"), ["2.400×", "4.100×", "+1.700×"])
        self.assertEqual(row("Google spend"), ["$0.00", "$10,000.00", "+$10,000.00"])
        self.assertEqual(row("TikTok spend"), ["$10,000.00", "$0.00", "-$10,000.00"])
        pie, bars = [json.loads(chart.proto.spec)["data"][0] for chart in app.get("plotly_chart")]
        self.assertEqual(pie["values"], [0, 0, 100])
        self.assertEqual(bars["x"], [0, 0, 24000])
        app.toggle(key="comparing").set_value(False).run()
        app.slider(key="Facebook").set_value(100).run()
        app.toggle(key="comparing").set_value(True).run()
        self.assertEqual(row("Estimated revenue"), ["$32,000.00", "$41,000.00", "+$9,000.00"])
        app.slider(key="budget").set_value(0).run()
        self.assertEqual(row("Blended ROAS"), ["N/A"] * 3)
        self.assertEqual(row("Google spend"), ["$0.00"] * 3)
        next(button for button in app.button if button.label == "Copy current allocation").click().run()
        self.assertEqual(app.slider(key="proposed_Facebook").value, 100)
        app.button[0].click().run()
        self.assertEqual(row("Estimated revenue"), ["$34,450.00", "$34,450.00", "$0.00"])
        self.assertEqual(app.slider(key="proposed_Facebook").value, 35)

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
