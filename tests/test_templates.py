# -*- coding: utf-8 -*-
"""
Comprehensive Unit & XML Structure Tests for Specialized Infographic Templates.
Verifies:
- 4 Specialized Templates (ClientMeeting, LoudThinking, OneOnOne, SprintPlanning).
- Multilingual content support across Hungarian (HU), English (EN), German (DE), and Spanish (ES).
- 100% well-formed SVG/XML (parsed via xml.etree.ElementTree).
- Strict viewBox (0 0 1280 800), gradient definitions, and conduit paths.
- Template auto-detection heuristics and TemplateEngine integration.
"""

import os
import tempfile
import unittest
import xml.etree.ElementTree as ET

from src.visual.templates import (
    BaseInfographicTemplate,
    ClientMeetingTemplate,
    LoudThinkingTemplate,
    OneOnOneTemplate,
    SprintPlanningTemplate,
    TemplateFactory,
    TemplateEngine,
    escape_xml,
)
from src.visual.scenarios import SCENARIO_DATA


class TestSpecializedTemplates(unittest.TestCase):
    """Test suite for the Track 3 visual template specialization engine."""

    def setUp(self):
        # Multilingual sample payloads
        self.sample_hu = {
            "title": "Ügyfélszolgálati Áttörés & Helyi AI",
            "subtitle": "Kliens Bizalmi Megállapodás & Hangrögzítés",
            "category": "ÜGYFÉL MEGBESZÉLÉS • KÖVETELMÉNYEK",
            "duration": "08:45",
            "date": "2026. nov. 15.",
            "language": "hu",
            "desc_lines": [
                "Átfogó specifikáció és szigorú adatvédelmi",
                "szabályzat a pénteki éles bevezetéshez."
            ],
            "participants": [
                {"name": "Kovács Tamás (Megbízó)", "note": "Követeli: 100% felhőmentesség", "avatar": "KT", "color": "#3b82f6"},
                {"name": "Nagy Gábor (Tech Lead)", "note": "Garantálja: Lokális Whisper & Qwen", "avatar": "NG", "color": "#10b981"}
            ],
            "thesis": {
                "tag": "FŐ TÉZIS",
                "title": "Zéró Külső Adatforgalom",
                "body_lines": [
                    "A magyar nyelvű banki hangfelvételek",
                    "soha nem kerülhetnek külső felhőbe.",
                    "Helyi kvantált Whisper és SLM szükséges."
                ],
                "conclusion": "➔ 100% On-Device / Helyi feldolgozás"
            },
            "metrics": [
                {"val": "0%", "label": "CLOUD KITETTSÉG", "color": "#0284c7"},
                {"val": "<120ms", "label": "KÉSLELTETÉS", "color": "#059669"},
                {"val": "3 Nap", "label": "PILOTIG", "color": "#d97706"}
            ],
            "constraints": {
                "title": "SZIGORÚ ADATVÉDELMI ELŐÍRÁSOK",
                "badge": "KÖTELEZŐ",
                "cards": [
                    {
                        "icon": "🛑",
                        "title": "Felhős API-k Teljes Tiltása",
                        "pill": "SE OPENAI / CLAUDE",
                        "sub": "Minden adat helyi szerveren marad.",
                        "details": ["GDPR 28. cikkely szerinti kötelezettség;", "zéró külső telemetria."]
                    },
                    {
                        "icon": "🗑️",
                        "title": "Azonnali Hang-Megsemmisítés",
                        "pill": "ZERO RETENTION",
                        "sub": "Feldolgozás utáni bináris wipe.",
                        "details": ["A memóriapuffer azonnali felülírása;", "csak a strukturált kivonat tárolódik."]
                    }
                ]
            },
            "pipeline": {
                "title": "HELYI FELDOLGOZÁSI LÉPÉSEK",
                "badge": "4 FÁZIS",
                "steps": [
                    {"num": "1", "title": "Opus 20 kbps Puffer", "desc": "Zárt RAM pufferelés"},
                    {"num": "2", "title": "Whisper int8 STT", "desc": "Magyar szómegértés CTranslate2-vel"},
                    {"num": "3", "title": "Algoritmikus Extrakció", "desc": "Zero-LLM feladatkinyerés"},
                    {"num": "✓", "title": "Cephalo SQLite Vault", "desc": "Biztonságos mentés", "is_final": True}
                ]
            },
            "roadmap": {
                "title": "SZÁLLÍTÁSI FELELŐSÖK & DÁTUMOK",
                "section": "ÜTEMTERV",
                "footer_badge": "Jóváhagyva ✓",
                "items": [
                    {
                        "owner": "KOVÁCS TAMÁS",
                        "avatar": "KT",
                        "pill": "BEMENET",
                        "title": "Tesztminták Átadása",
                        "desc_lines": ["Anonimizált hangminták", "átadása a staging gépre."],
                        "deadline": "📅 Hétfő 09:00"
                    },
                    {
                        "owner": "NAGY GÁBOR",
                        "avatar": "NG",
                        "pill": "KRITIKUS",
                        "title": "Helyi Modell Telepítés",
                        "desc_lines": ["Whisper és SLM tesztek", "futtatása zárt hálózaton."],
                        "deadline": "📅 Szerda 15:00"
                    }
                ]
            }
        }

        self.sample_en = {
            "title": "Sprint 42 Technical Architecture Sync",
            "subtitle": "Two-Week Velocity & Core Deliverables",
            "category": "SPRINT PLANNING • AGILE CADENCE",
            "duration": "45:00",
            "date": "Nov 16, 2026",
            "language": "en",
            "desc_lines": [
                "Engineering alignment on on-device voice transcription",
                "and zero-slop architectural refactoring."
            ],
            "participants": [
                {"name": "Sarah (Tech Lead)", "note": "Focus: Whisper int8 & CTranslate2", "avatar": "ST", "color": "#3b82f6"},
                {"name": "Alex (Core Engineer)", "note": "Focus: SQLite Vault & Zero-LLM pipeline", "avatar": "AE", "color": "#10b981"}
            ],
            "thesis": {
                "tag": "SPRINT OBJECTIVE",
                "title": "Full Offline MVP Delivery",
                "body_lines": [
                    "Complete local audio recording and VAD pause detection,",
                    "ensuring zero latency overhead and strict privacy.",
                    "Target 100% unit test coverage."
                ],
                "conclusion": "➔ Ready for Executive Demo"
            },
            "metrics": [
                {"val": "48 SP", "label": "CAPACITY", "color": "#0284c7"},
                {"val": "100%", "label": "AVAILABILITY", "color": "#059669"},
                {"val": "0 Blocker", "label": "RISK SCORE", "color": "#16a34a"}
            ]
        }

        self.sample_de = {
            "title": "1-on-1 Feedback & Zielabstimmung",
            "subtitle": "Gemeinsamer Nordstern & Entwicklung",
            "category": "1-ON-1 MITARBEITERGESPRÄCH",
            "duration": "30:00",
            "date": "17. Nov. 2026",
            "language": "de",
            "desc_lines": [
                "Halbjährliche Leistungs- und Wachstumsabstimmung",
                "für das On-Device Entwicklerteam."
            ],
            "participants": [
                {"name": "Stefan (Teamleiter)", "note": "Fokus: Mitarbeiterförderung", "avatar": "S", "color": "#4f46e5"},
                {"name": "Lisa (Senior Entwicklerin)", "note": "Fokus: Architekturverantwortung", "avatar": "L", "color": "#059669"}
            ],
            "thesis": {
                "tag": "GEMEINSAMER NORDSTERN",
                "title": "Autonome Modulverantwortung",
                "body_lines": [
                    "Vollständige technische Verantwortung für den Offline-RAG,",
                    "Förderung von Junior-Entwicklern durch Mentoring",
                    "und strikte Einhaltung der Datenschutzstandards."
                ],
                "conclusion": "➔ Beförderungsziel für Q4 erreicht"
            },
            "metrics": [
                {"val": "10/10", "label": "TEAM-MOMENTUM", "color": "#059669"},
                {"val": "2 Wochen", "label": "ZYKLUS", "color": "#4f46e5"},
                {"val": "3 Ziele", "label": "VEREINBART", "color": "#d97706"}
            ]
        }

        self.sample_es = {
            "title": "Reflexión en Voz Alta: Memoria y Batería",
            "subtitle": "Presupuesto RAM en Dispositivos Móviles",
            "category": "SOLILOQUIO • PENSAMIENTO EN VOZ ALTA",
            "duration": "04:15",
            "date": "18 de nov. de 2026",
            "language": "es",
            "desc_lines": [
                "Análisis de límites térmicos y detección de silencio",
                "para grabación de notas de voz en segundo plano."
            ],
            "monologue": True,
            "speaker_count": 1,
            "participants": [
                {"name": "Carlos (Investigador)", "note": "Soliloquio en solitario", "avatar": "C", "color": "#f59e0b"}
            ],
            "thesis": {
                "tag": "EPIFANÍA CENTRAL",
                "title": "Cero Sobrecalentamiento Térmico",
                "body_lines": [
                    "No se deben ejecutar modelos pesados en segundo plano.",
                    "Solo eventos discretos gobernados por VAD de silencio",
                    "tienen permitido despertar la inferencia."
                ],
                "conclusion": "➔ Consumo pico de RAM < 400 MB"
            },
            "metrics": [
                {"val": "<400MB", "label": "RAM MÁXIMA", "color": "#0284c7"},
                {"val": "20 kbps", "label": "AUDIO OPUS", "color": "#059669"},
                {"val": "8-10s", "label": "VAD SILENCIO", "color": "#d97706"}
            ]
        }

    def _verify_svg_validity(self, svg_str: str, template_name: str):
        """Helper to assert that generated SVG is well-formed XML and meets specifications."""
        self.assertIsInstance(svg_str, str)
        self.assertTrue(svg_str.strip().startswith("<svg"), f"{template_name} does not start with <svg")
        self.assertTrue(svg_str.strip().endswith("</svg>"), f"{template_name} does not end with </svg>")
        self.assertIn('viewBox="0 0 1280 800"', svg_str)
        self.assertIn('width="1280"', svg_str)
        self.assertIn('height="800"', svg_str)
        self.assertIn("<defs>", svg_str)
        self.assertIn("canvasGlow", svg_str)
        self.assertIn("softCardShadow", svg_str)
        self.assertIn("lightGridDots", svg_str)
        self.assertIn("CEPHALO", svg_str)

        # Parse with strict XML parser to guarantee zero XML syntax errors
        try:
            root = ET.fromstring(svg_str)
            self.assertEqual(root.tag, "{http://www.w3.org/2000/svg}svg")
        except ET.ParseError as e:
            self.fail(f"Invalid XML syntax in {template_name}: {e}")

    def test_client_meeting_template_rendering(self):
        """Test ClientMeetingTemplate renders valid SVG with HU, EN, DE, and ES data."""
        tmpl = ClientMeetingTemplate()
        self.assertEqual(tmpl.template_id, "client_meeting")

        for lang, payload in [("HU", self.sample_hu), ("EN", self.sample_en), ("DE", self.sample_de), ("ES", self.sample_es)]:
            svg = tmpl.render(payload)
            self._verify_svg_validity(svg, f"ClientMeetingTemplate ({lang})")
            self.assertIn("KONSZENZUS", svg)
            self.assertIn(escape_xml(payload["title"]), svg)

    def test_loud_thinking_template_rendering(self):
        """Test LoudThinkingTemplate renders valid SVG with expanded 38% Hero Hub."""
        tmpl = LoudThinkingTemplate()
        self.assertEqual(tmpl.template_id, "loud_thinking")

        for lang, payload in [("HU", self.sample_hu), ("EN", self.sample_en), ("DE", self.sample_de), ("ES", self.sample_es)]:
            svg = tmpl.render(payload)
            self._verify_svg_validity(svg, f"LoudThinkingTemplate ({lang})")
            self.assertIn("KÖZPONTI FELISMERÉS", svg)
            self.assertIn("TRADE-OFFS", svg)
            self.assertIn(escape_xml(payload["title"]), svg)

    def test_one_on_one_template_rendering(self):
        """Test OneOnOneTemplate renders valid SVG with North Star and Feedback islands."""
        tmpl = OneOnOneTemplate()
        self.assertEqual(tmpl.template_id, "one_on_one")

        for lang, payload in [("HU", self.sample_hu), ("EN", self.sample_en), ("DE", self.sample_de), ("ES", self.sample_es)]:
            svg = tmpl.render(payload)
            self._verify_svg_validity(svg, f"OneOnOneTemplate ({lang})")
            self.assertIn("STRATÉGIAI ALIGNMENT", svg)
            self.assertIn("1-ON-1", svg)
            self.assertIn(escape_xml(payload["title"]), svg)

    def test_sprint_planning_template_rendering(self):
        """Test SprintPlanningTemplate renders valid SVG with Story Points and Blockers."""
        tmpl = SprintPlanningTemplate()
        self.assertEqual(tmpl.template_id, "sprint_planning")

        for lang, payload in [("HU", self.sample_hu), ("EN", self.sample_en), ("DE", self.sample_de), ("ES", self.sample_es)]:
            svg = tmpl.render(payload)
            self._verify_svg_validity(svg, f"SprintPlanningTemplate ({lang})")
            self.assertIn("SPRINT KÖZPONT", svg)
            self.assertIn("SPRINT", svg)
            self.assertIn(escape_xml(payload["title"]), svg)

    def test_xml_escaping_with_special_characters(self):
        """Test that treacherous XML special characters (<, >, &, \", ') do not break SVG XML."""
        nasty_payload = {
            "title": "Danger & Risk <Test> \"Special\" 'Chars'",
            "subtitle": "A & B -> C < 100 && D > 50",
            "category": "TEST & VALIDATION <XML>",
            "duration": "05:00",
            "date": "2026. nov. 17.",
            "desc_lines": [
                "Checking <tags> and &amp; entities",
                "Ensure \"quotes\" & 'apostrophes' parse safely"
            ],
            "thesis": {
                "tag": "TEST & CHECK",
                "title": "Formula: x < y & a > b",
                "body_lines": ["Line with <special> & characters", "Another \"line\" with 'ticks'"],
                "conclusion": "➔ Safe & Valid <Result>"
            }
        }
        for tmpl_id in TemplateFactory.list_templates():
            tmpl = TemplateFactory.get_template(tmpl_id)
            svg = tmpl.render(nasty_payload)
            self._verify_svg_validity(svg, f"{tmpl_id} with special characters")

    def test_template_factory_registration_and_aliases(self):
        """Verify TemplateFactory registers all 4 templates and responds to aliases."""
        templates = TemplateFactory.list_templates()
        self.assertEqual(len(templates), 4)
        self.assertIn("client_meeting", templates)
        self.assertIn("loud_thinking", templates)
        self.assertIn("one_on_one", templates)
        self.assertIn("sprint_planning", templates)

        # Aliases
        self.assertIsInstance(TemplateFactory.get_template("client"), ClientMeetingTemplate)
        self.assertIsInstance(TemplateFactory.get_template("meeting"), ClientMeetingTemplate)
        self.assertIsInstance(TemplateFactory.get_template("solo"), LoudThinkingTemplate)
        self.assertIsInstance(TemplateFactory.get_template("reflection"), LoudThinkingTemplate)
        self.assertIsInstance(TemplateFactory.get_template("1on1"), OneOnOneTemplate)
        self.assertIsInstance(TemplateFactory.get_template("1-on-1"), OneOnOneTemplate)
        self.assertIsInstance(TemplateFactory.get_template("sprint"), SprintPlanningTemplate)
        self.assertIsInstance(TemplateFactory.get_template("planning"), SprintPlanningTemplate)

        with self.assertRaises(ValueError):
            TemplateFactory.get_template("non_existent_template")

    def test_template_auto_detection_heuristics(self):
        """Verify auto-detection maps transcripts to appropriate templates."""
        # 1. Monologue / 1 speaker -> loud_thinking
        solo_data = {"monologue": True, "speaker_count": 1, "title": "Reflexió a kávézóban"}
        self.assertEqual(TemplateFactory.detect_template(solo_data), "loud_thinking")

        solo_kw = {"title": "Hangos gondolkodás az architektúráról", "keywords": ["epiphany", "dilemma"]}
        self.assertEqual(TemplateFactory.detect_template(solo_kw), "loud_thinking")

        # 2. 1-on-1 keywords -> one_on_one
        one_on_one_data = {
            "speaker_count": 2,
            "title": "Negyedéves 1-on-1 Személyes Fejlődési Értékelés",
            "keywords": ["feedback", "coaching", "alignment"]
        }
        self.assertEqual(TemplateFactory.detect_template(one_on_one_data), "one_on_one")

        # 3. Sprint planning keywords -> sprint_planning
        sprint_data = {
            "title": "Sprint 43 Backlog Tervezés & Scrum Sync",
            "keywords": ["story points", "blocker", "enabler"]
        }
        self.assertEqual(TemplateFactory.detect_template(sprint_data), "sprint_planning")

        # 4. Client meeting keywords -> client_meeting
        client_data = {
            "title": "Megbízói Egyeztetés és Követelmény Specifikáció",
            "keywords": ["szerződés", "audit", "ügyfél"]
        }
        self.assertEqual(TemplateFactory.detect_template(client_data), "client_meeting")

    def test_template_engine_unified_render_and_export(self):
        """Test TemplateEngine unified render interface and SVG file writing."""
        svg_auto = TemplateEngine.render("auto", self.sample_hu)
        self._verify_svg_validity(svg_auto, "TemplateEngine auto-render")

        with tempfile.TemporaryDirectory() as tmp_dir:
            out_svg = os.path.join(tmp_dir, "test_render.svg")
            res_path = TemplateEngine.export_svg(svg_auto, out_svg)
            self.assertTrue(os.path.exists(res_path))
            self.assertGreater(os.path.getsize(res_path), 5000)

    def test_render_all_existing_scenarios_in_all_templates(self):
        """Test that every scenario in SCENARIO_DATA can render in all 4 specialized templates without error."""
        for scenario_key, scenario_data in SCENARIO_DATA.items():
            for tmpl_id in TemplateFactory.list_templates():
                tmpl = TemplateFactory.get_template(tmpl_id)
                svg = tmpl.render(scenario_data)
                self._verify_svg_validity(svg, f"{tmpl_id} with {scenario_key}")


if __name__ == "__main__":
    unittest.main()
