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

    def test_bright_hybrid_engine_xml_escaping(self) -> None:
        """Test BrightInfographicEngine escapes XML special characters in scenario fields."""
        import xml.etree.ElementTree as ET
        from unittest.mock import patch
        from src.visual import bright_hybrid_engine as bhe

        malicious = {
            "category": 'CAT & <script>"1"',
            "title": "Title <tag> & 'quote'",
            "subtitle": "Sub & <bad>",
            "desc_lines": ["Line 1 <x>", "Line 2 & y"],
            "participants": [{"name": "A & B", "note": "<script>alert(1)</script>", "avatar": "<A>"}],
            "thesis": {"tag": "<T>", "title": "T & T", "body_lines": ["B<1>"], "conclusion": "C & D"},
            "metrics": [{"val": "10<", "label": "L&M"}],
            "constraints": {"title": "C<1>", "badge": "B&2", "cards": [{"title": "<Card>", "pill": "P&1", "sub": "S<2>", "details": ["D&1"]}]},
            "pipeline": {"title": "P<1>", "badge": "B&2", "steps": [{"num": "1<", "title": "S&1", "desc": "D<2>"}]},
            "roadmap": {"title": "R<1>", "section": "S&1", "footer_badge": "F<1>", "items": [{"owner": "O&1", "avatar": "<O>", "pill": "P<1>", "title": "T&1", "desc_lines": ["D<1>"], "deadline": "D&2"}]},
        }
        with patch.dict(bhe.SCENARIO_DATA, {"malicious": malicious}):
            svg = BrightInfographicEngine.render_bright_scenario_svg("malicious")
        self.assertNotIn("<script>", svg)
        ET.fromstring(svg)

    def test_cli_directory_inputs_exit_cleanly(self) -> None:
        """Test CLI extract and ingest-audio reject directory paths without tracebacks."""
        import subprocess
        import sys
        for subcmd in ("extract", "ingest-audio"):
            proc = subprocess.run(
                [sys.executable, "-m", "src.cli.main", subcmd, "/tmp"],
                capture_output=True,
                text=True,
                timeout=15,
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertNotIn("Traceback", proc.stdout + proc.stderr)

    def test_cli_binary_extract_and_invalid_serve_port_exit_cleanly(self) -> None:
        """Test CLI extract on non-UTF-8 file and serve with invalid ports exit cleanly."""
        import os
        import subprocess
        import sys
        import tempfile

        with tempfile.NamedTemporaryFile(suffix=".bin", delete=False) as tf:
            tf.write(b"\xff\xfe\x00\x80invalid-utf8")
            bin_path = tf.name
        try:
            proc = subprocess.run(
                [sys.executable, "-m", "src.cli.main", "extract", bin_path],
                capture_output=True,
                text=True,
                timeout=15,
            )
            self.assertEqual(proc.returncode, 1)
            self.assertNotIn("Traceback", proc.stdout + proc.stderr)
        finally:
            if os.path.exists(bin_path):
                os.remove(bin_path)

        for bad_port in ("0", "70000"):
            proc = subprocess.run(
                [sys.executable, "-m", "src.cli.main", "serve", "--port", bad_port],
                capture_output=True,
                text=True,
                timeout=15,
            )
            self.assertEqual(proc.returncode, 1)
            self.assertNotIn("Traceback", proc.stdout + proc.stderr)


if __name__ == "__main__":
    unittest.main()
