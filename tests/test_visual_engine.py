# -*- coding: utf-8 -*-
"""Unit tests for the Visual Infographic and SVG Engine."""

import unittest
from src.visual import (
    BrightInfographicEngine,
    SCENARIO_DATA,
    SvgPalette,
    render_bento_card,
    render_cubic_conduit,
    render_pill,
    render_avatar,
)


class TestVisualEngine(unittest.TestCase):
    def test_all_scenarios_render_valid_svg(self):
        """Verify that every scenario in SCENARIO_DATA renders a valid 1280x800 SVG."""
        self.assertGreaterEqual(len(SCENARIO_DATA), 5)
        for key in SCENARIO_DATA:
            svg = BrightInfographicEngine.render_bright_scenario_svg(key)
            self.assertTrue(svg.startswith("<svg"), f"{key} did not start with <svg")
            self.assertTrue(svg.strip().endswith("</svg>"), f"{key} did not end with </svg>")
            self.assertIn('viewBox="0 0 1280 800"', svg)
            self.assertIn('width="1280"', svg)
            self.assertIn('height="800"', svg)
            # Ensure bright palette tokens are used
            self.assertIn("#f8fafc", svg)
            self.assertIn("CEPHALO EXECUTIVE VISUAL SYNTHESIS", svg)

    def test_svg_utils_primitives(self):
        """Test SVG utility helpers generate well-formed SVG snippets."""
        card = render_bento_card(10, 20, 300, 200, rx=16)
        self.assertIn('<rect x="10"', card)
        self.assertIn('width="300"', card)
        self.assertIn('rx="16"', card)

        conduit = render_cubic_conduit(0, 0, 100, 100, dashed=True, marker_end="arrowHead")
        self.assertIn("<path d=\"M 0 0 C", conduit)
        self.assertIn("stroke-dasharray=\"4,4\"", conduit)
        self.assertIn("marker-end=\"url(#arrowHead)\"", conduit)

        pill = render_pill(10, 10, "CRITICAL", "#ffe4e6", "#be123c")
        self.assertIn("CRITICAL", pill)
        self.assertIn("#ffe4e6", pill)

        avatar = render_avatar(50, 50, 12, "G", "#10b981")
        self.assertIn("<circle cx=\"50\" cy=\"50\" r=\"12\"", avatar)
        self.assertIn(">G</text>", avatar)

    def test_svg_utils_xml_escaping(self) -> None:
        """Test render_pill and render_avatar escape XML special characters."""
        pill = render_pill(0, 0, '<script>&"\'', "#fff", "#000")
        self.assertNotIn("<script>", pill)
        self.assertIn("&lt;script&gt;&amp;&quot;&#x27;", pill)

        avatar = render_avatar(10, 10, 8, "<A&B>", "#000")
        self.assertNotIn("<A&B>", avatar)
        self.assertIn("&lt;A&amp;B&gt;", avatar)


if __name__ == "__main__":
    unittest.main()
