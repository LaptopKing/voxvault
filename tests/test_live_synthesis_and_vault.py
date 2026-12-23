# -*- coding: utf-8 -*-
"""End-to-end tests for live transcript-to-Bento synthesis, SQLite Vault search, CLI, and Studio API."""

import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

from src.cli.main import create_studio_server
from src.storage.sqlite_vault import SqliteVault
from src.visual.transcript_adapter import synthesize_from_text


class TestLiveSynthesisAndVault(unittest.TestCase):
    def _assert_valid_svg(self, svg: str, label: str) -> None:
        self.assertTrue(svg.startswith("<svg"), f"{label}: missing <svg prefix")
        self.assertTrue(svg.strip().endswith("</svg>"), f"{label}: missing </svg> suffix")
        root = ET.fromstring(svg)
        self.assertEqual(root.tag, "{http://www.w3.org/2000/svg}svg")

    def test_synthesize_multilingual_and_all_templates(self) -> None:
        samples = [
            ("en", "Alice: We must keep audio local. Bob: I will ship the Opus buffer by Friday noon."),
            ("hu", "Meg kell írnom az Opus tömörítőt péntekig. Nem szabad felhőt használni."),
            ("de", "Stefan: Wir müssen die Daten lokal halten. Lisa: Ich erstelle den Prototyp bis Freitag."),
            ("es", "Tengo que compilar sqlite-vec para el viernes. No quiero depender de internet."),
        ]
        for lang, text in samples:
            for tmpl in ("auto", "client_meeting", "loud_thinking", "one_on_one", "sprint_planning"):
                res = synthesize_from_text(text=text, title=f"Sample {lang} <test> & 'ok'", lang=lang, template=tmpl)
                self._assert_valid_svg(res["svg"], f"{lang}/{tmpl}")
                self.assertLess(res["latency_ms"], 50.0)
                self.assertTrue(res["mindmap_markdown"].startswith("# "))
                self.assertGreaterEqual(len(res["action_items"]), 1)
                self.assertEqual(res["note"].metadata["template"], res["template"])

    def test_vault_search_and_delete(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = os.path.join(tmp, "vault.db")
            vault = SqliteVault(db_path)

            s1 = synthesize_from_text(
                "Alice: We must audit encryption keys. Bob: I will benchmark whisper.cpp by Friday.",
                title="Security Audit",
                lang="en",
                note_id="note-sec-1",
            )
            s2 = synthesize_from_text(
                "Solo monologue on battery drain and Opus compression.",
                title="Mobile Reflection",
                lang="en",
                note_id="note-mob-2",
            )
            vault.save_note(s1["note"])
            vault.save_note(s2["note"])

            all_notes = vault.list_notes()
            self.assertEqual(len(all_notes), 2)
            self.assertIn("action_count", all_notes[0])

            # Search matches title, transcript, and action item text
            self.assertEqual([r["id"] for r in vault.search_notes("Audit")], ["note-sec-1"])
            self.assertEqual([r["id"] for r in vault.search_notes("Opus")], ["note-mob-2"])
            self.assertEqual([r["id"] for r in vault.search_notes("whisper.cpp")], ["note-sec-1"])
            self.assertEqual(len(vault.search_notes("")), 2)

            # Delete cascades to action_items
            self.assertTrue(vault.delete_note("note-sec-1"))
            self.assertFalse(vault.delete_note("note-sec-1"))
            self.assertIsNone(vault.get_note("note-sec-1"))
            with vault._get_connection() as conn:
                left = conn.execute("SELECT COUNT(*) FROM action_items WHERE note_id = ?", ("note-sec-1",)).fetchone()[0]
                self.assertEqual(left, 0)

    def test_cli_end_to_end_extract_visualize_and_vault(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = os.path.join(tmp, "cli.db")
            svg_extract = os.path.join(tmp, "extracted.svg")
            svg_vis = os.path.join(tmp, "custom.svg")
            svg_export = os.path.join(tmp, "exported.svg")

            # extract --save --svg --json
            proc = subprocess.run(
                [
                    sys.executable, "-m", "src.cli.main", "extract",
                    "Alice: We must stay 100% offline. Bob: I will optimize sqlite-vec by Friday.",
                    "--lang", "en", "--title", "CLI Sync", "--save", "--db", db_path,
                    "--svg", svg_extract, "--json",
                ],
                capture_output=True, text=True, check=True, timeout=15,
            )
            payload = json.loads(proc.stdout)
            self.assertTrue(payload["saved"])
            self.assertTrue(os.path.isfile(svg_extract))
            note_id = payload["note_id"]

            # visualize --text
            subprocess.run(
                [
                    sys.executable, "-m", "src.cli.main", "visualize",
                    "--text", "Solo loud thinking monologue about memory limits.",
                    "--lang", "en", "--title", "Custom Poster", "--output", svg_vis, "--save", "--db", db_path,
                ],
                capture_output=True, text=True, check=True, timeout=15,
            )
            self.assertTrue(os.path.isfile(svg_vis))

            # vault list / search / show / export
            list_proc = subprocess.run(
                [sys.executable, "-m", "src.cli.main", "vault", "list", "--db", db_path, "--json"],
                capture_output=True, text=True, check=True, timeout=15,
            )
            self.assertEqual(len(json.loads(list_proc.stdout)["notes"]), 2)

            search_proc = subprocess.run(
                [sys.executable, "-m", "src.cli.main", "vault", "search", "sqlite-vec", "--db", db_path, "--json"],
                capture_output=True, text=True, check=True, timeout=15,
            )
            self.assertEqual(json.loads(search_proc.stdout)["notes"][0]["id"], note_id)

            show_proc = subprocess.run(
                [sys.executable, "-m", "src.cli.main", "vault", "show", note_id, "--db", db_path, "--json"],
                capture_output=True, text=True, check=True, timeout=15,
            )
            self.assertEqual(json.loads(show_proc.stdout)["title"], "CLI Sync")

            subprocess.run(
                [sys.executable, "-m", "src.cli.main", "vault", "export", note_id, "--db", db_path, "--svg", svg_export],
                capture_output=True, text=True, check=True, timeout=15,
            )
            self.assertTrue(os.path.isfile(svg_export))
            with open(svg_export, "r", encoding="utf-8") as f:
                self._assert_valid_svg(f.read(), "vault export")

    def test_studio_http_api(self) -> None:
        repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        web_dir = os.path.join(repo_root, "web")
        with tempfile.TemporaryDirectory() as tmp:
            db_path = os.path.join(tmp, "studio.db")
            server = create_studio_server(port=0, web_dir=web_dir, db_path=db_path)
            port = server.server_address[1]
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            base = f"http://127.0.0.1:{port}"
            try:
                # 1. Static Studio UI
                with urllib.request.urlopen(f"{base}/") as resp:
                    self.assertEqual(resp.status, 200)
                    html = resp.read().decode("utf-8")
                    self.assertIn("VoxVault", html)
                    self.assertIn("Try Your Own Note", html)

                # 2. POST /api/synthesize with save=true
                body = json.dumps({
                    "title": "API Sprint Sync",
                    "lang": "en",
                    "template": "auto",
                    "text": "Sprint planning backlog. Blocker: audio latency. I will fix it by Thursday.",
                    "save": True,
                }).encode("utf-8")
                req = urllib.request.Request(
                    f"{base}/api/synthesize",
                    data=body,
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with urllib.request.urlopen(req) as resp:
                    self.assertEqual(resp.status, 200)
                    data = json.loads(resp.read().decode("utf-8"))
                self.assertTrue(data["saved"])
                self.assertEqual(data["template"], "sprint_planning")
                self._assert_valid_svg(data["svg"], "api synthesize")
                note_id = data["id"]

                # 3. GET /api/notes and search
                with urllib.request.urlopen(f"{base}/api/notes?q=latency") as resp:
                    self.assertEqual(resp.status, 200)
                    notes = json.loads(resp.read().decode("utf-8"))["notes"]
                self.assertEqual([n["id"] for n in notes], [note_id])

                # 4. GET /api/notes/<id> and 404
                with urllib.request.urlopen(f"{base}/api/notes/{note_id}") as resp:
                    self.assertEqual(resp.status, 200)
                    loaded = json.loads(resp.read().decode("utf-8"))
                self.assertEqual(loaded["title"], "API Sprint Sync")
                self._assert_valid_svg(loaded["svg"], "api get note")

                with self.assertRaises(urllib.error.HTTPError) as ctx404:
                    urllib.request.urlopen(f"{base}/api/notes/does-not-exist")
                self.assertEqual(ctx404.exception.code, 404)

                # 5. Empty text -> 400
                bad_req = urllib.request.Request(
                    f"{base}/api/synthesize",
                    data=json.dumps({"text": "   "}).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with self.assertRaises(urllib.error.HTTPError) as ctx400:
                    urllib.request.urlopen(bad_req)
                self.assertEqual(ctx400.exception.code, 400)

                # 6. Oversized body -> 413
                huge_req = urllib.request.Request(
                    f"{base}/api/synthesize",
                    data=b"A" * 270_000,
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with self.assertRaises(urllib.error.HTTPError) as ctx413:
                    urllib.request.urlopen(huge_req)
                self.assertEqual(ctx413.exception.code, 413)
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=2)


if __name__ == "__main__":
    unittest.main()
