import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import update_telemetry  # noqa: E402


class TestPortfolioTelemetry(unittest.TestCase):
    def test_aggregate_repos_excludes_profile_and_forks(self):
        raw_repos = [
            {"name": "m-zeeshanbaitussalam", "fork": False, "language": None, "stargazers_count": 0, "forks_count": 0, "has_pages": False},
            {"name": "some-fork", "fork": True, "language": "Python", "stargazers_count": 99, "forks_count": 5, "has_pages": False},
            {"name": "AeroRF-Swarm", "fork": False, "language": "Python", "stargazers_count": 1, "forks_count": 0, "has_pages": True},
            {"name": "ESP32-DualLink-RC-TX", "fork": False, "language": "C++", "stargazers_count": 0, "forks_count": 0, "has_pages": False},
            {"name": "CNC-Costing-Calculator", "fork": False, "language": "HTML", "stargazers_count": 0, "forks_count": 0, "has_pages": True},
        ]
        stats = update_telemetry.aggregate_repos(raw_repos, owner="m-zeeshanbaitussalam")
        self.assertEqual(stats["portfolio_repos"], 3)
        self.assertEqual(stats["live_pages_apps"], 2)
        self.assertEqual(stats["total_stars"], 1)
        self.assertEqual(stats["total_forks"], 0)
        self.assertEqual(stats["languages"]["Python"], 1)
        self.assertEqual(stats["languages"]["C++"], 1)
        self.assertEqual(stats["languages"]["HTML"], 1)
        self.assertEqual(stats["custom_pcbs"], 27)

    def test_hero_svg_is_valid_xml_and_has_smil_and_no_script(self):
        svg_text = update_telemetry.render_hero_svg(update_telemetry.DEFAULT_SNAPSHOT)
        root = ET.fromstring(svg_text)
        self.assertTrue(root.tag.endswith("svg"))
        self.assertEqual(root.attrib.get("viewBox"), "0 0 1200 320")
        self.assertNotIn("<script", svg_text.lower())
        self.assertNotIn("@import", svg_text.lower())
        self.assertIn("Muhammad Zeeshan", svg_text)
        self.assertIn("32 MIT REPOS", svg_text)
        self.assertIn("11 LIVE APPS", svg_text)
        self.assertIn("<animateTransform", svg_text)

    def test_telemetry_svg_is_valid_xml_and_escapes_entities(self):
        snapshot = dict(update_telemetry.DEFAULT_SNAPSHOT)
        snapshot["languages"] = {"Python": 25, "C++": 5, "JavaScript": 1, "HTML": 1}
        svg_text = update_telemetry.render_telemetry_svg(snapshot)
        root = ET.fromstring(svg_text)
        self.assertTrue(root.tag.endswith("svg"))
        self.assertEqual(root.attrib.get("viewBox"), "0 0 1200 215")
        self.assertNotIn("<script", svg_text.lower())
        self.assertIn("32 MIT Repositories", svg_text)
        self.assertIn("11 Live GitHub Pages", svg_text)
        self.assertIn("Python", svg_text)
        self.assertIn("C++", svg_text)


if __name__ == "__main__":
    unittest.main()
