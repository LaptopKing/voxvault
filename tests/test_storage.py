# -*- coding: utf-8 -*-
"""Unit tests for Storage Vault and Cephalo Bridge."""

import os
import tempfile
import unittest
from datetime import datetime

from src.core.models import ActionItem, Note
from src.storage import SqliteVault, CephaloSync


class TestStorageVault(unittest.TestCase):
    def setUp(self):
        self.tmp_file = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        self.db_path = self.tmp_file.name
        self.tmp_file.close()
        self.vault = SqliteVault(self.db_path)

    def tearDown(self):
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    def test_save_and_retrieve_note(self):
        note = Note(
            id="rec-001",
            title="Sprint Planning & Architecture",
            language="hu",
            category="Értekezlet",
            transcript="Fel kell építeni a modult péntekig.",
            summary="Architekturális terv egyeztetés.",
            mindmap_markdown="# Terv\n- Pont 1\n- Pont 2",
            action_items=[
                ActionItem(text="Modul építés", owner="Gábor", deadline="péntek", priority="CRITICAL")
            ],
            metadata={"source": "test"}
        )
        self.vault.save_note(note)

        loaded = self.vault.get_note("rec-001")
        self.assertIsNotNone(loaded)
        self.assertEqual(loaded.title, "Sprint Planning & Architecture")
        self.assertEqual(loaded.language, "hu")
        self.assertEqual(len(loaded.action_items), 1)
        self.assertEqual(loaded.action_items[0].owner, "Gábor")
        self.assertEqual(loaded.action_items[0].priority, "CRITICAL")

        notes_list = self.vault.list_notes()
        self.assertEqual(len(notes_list), 1)
        self.assertEqual(notes_list[0]["id"], "rec-001")

    def test_cephalo_export_markdown(self):
        tmp_dir = tempfile.mkdtemp()
        sync = CephaloSync(cephalo_root=tmp_dir)
        note = Note(
            id="sync-01",
            title="Daily Reflection",
            language="en",
            category="Solo Thinking",
            transcript="Reflecting on edge memory constraints.",
            action_items=[ActionItem(text="Benchmark 20kbps Opus")]
        )
        out_file = sync.export_note_to_markdown(note, target_dir=tmp_dir)
        self.assertTrue(os.path.exists(out_file))
        with open(out_file, "r", encoding="utf-8") as f:
            content = f.read()
            self.assertIn("Daily Reflection", content)
            self.assertIn("Benchmark 20kbps Opus", content)
            self.assertIn("voxvault", content)

    def test_cephalo_export_sanitizes_traversal_note_id(self) -> None:
        """Test export_note_to_markdown sanitizes path traversal characters in note.id."""
        tmp_dir = tempfile.mkdtemp()
        sync = CephaloSync(cephalo_root=tmp_dir)
        note = Note(
            id="../../evil/../../payload",
            title="Traversal Test",
            language="en",
            category="Solo Thinking",
            transcript="Testing path sanitization.",
        )
        out_file = sync.export_note_to_markdown(note, target_dir=tmp_dir)
        self.assertTrue(os.path.exists(out_file))
        self.assertTrue(os.path.realpath(out_file).startswith(os.path.realpath(tmp_dir) + os.sep))
        self.assertNotIn("..", os.path.basename(out_file))

    def test_cephalo_sync_default_and_env_root(self) -> None:
        """Test CephaloSync avoids hardcoded user home paths and respects CEPHALO_ROOT."""
        prev = os.environ.get("CEPHALO_ROOT")
        try:
            os.environ["CEPHALO_ROOT"] = "/tmp/custom-cephalo"
            sync_env = CephaloSync()
            self.assertEqual(sync_env.cephalo_root, "/tmp/custom-cephalo")

            os.environ.pop("CEPHALO_ROOT", None)
            sync_default = CephaloSync()
            self.assertEqual(sync_default.cephalo_root, os.path.expanduser("~/Cephalo"))
        finally:
            if prev is not None:
                os.environ["CEPHALO_ROOT"] = prev
            else:
                os.environ.pop("CEPHALO_ROOT", None)

    def test_web_studio_has_no_external_cdn_scripts(self) -> None:
        """Test web/index.html is 100% local with zero external CDN script tags."""
        repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        index_path = os.path.join(repo_root, "web", "index.html")
        with open(index_path, "r", encoding="utf-8") as f:
            html = f.read()
        self.assertNotIn("cdn.jsdelivr.net", html)
        self.assertNotIn('<script src="http', html)

    def test_web_studio_has_no_innerhtml_sinks(self) -> None:
        """Test build_web_studio.py and web/index.html have no innerHTML sinks."""
        repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        for rel in ("scripts/build_web_studio.py", "web/index.html"):
            with open(os.path.join(repo_root, rel), "r", encoding="utf-8") as f:
                self.assertNotIn(".innerHTML", f.read(), f"Found .innerHTML in {rel}")

    def test_sqlite_vault_enforces_foreign_keys_cascade(self) -> None:
        """Test deleting a note from SQLite cascades and deletes its action_items."""
        note = Note(
            id="fk-test-01",
            title="FK Cascade Test",
            language="en",
            category="Test",
            transcript="Testing foreign key cascade.",
            action_items=[ActionItem(text="Verify cascade delete")],
        )
        self.vault.save_note(note)
        with self.vault._get_connection() as conn:
            before = conn.execute(
                "SELECT COUNT(*) FROM action_items WHERE note_id = ?", ("fk-test-01",)
            ).fetchone()[0]
            self.assertEqual(before, 1)
            conn.execute("DELETE FROM notes WHERE id = ?", ("fk-test-01",))
            after = conn.execute(
                "SELECT COUNT(*) FROM action_items WHERE note_id = ?", ("fk-test-01",)
            ).fetchone()[0]
            self.assertEqual(after, 0)

    def test_legacy_schema_migration_and_corrupt_metadata_recovery(self) -> None:
        """Test opening an old minimal-schema DB auto-migrates columns and tolerates corrupt JSON/timestamps."""
        import sqlite3

        legacy_file = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        legacy_path = legacy_file.name
        legacy_file.close()
        try:
            conn = sqlite3.connect(legacy_path)
            conn.executescript("""
                CREATE TABLE notes (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    language TEXT NOT NULL,
                    category TEXT NOT NULL,
                    transcript TEXT NOT NULL
                );
                CREATE TABLE action_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    note_id TEXT NOT NULL,
                    task_text TEXT NOT NULL
                );
                INSERT INTO notes (id, title, language, category, transcript)
                VALUES ('legacy-1', 'Old Note', 'en', 'Solo', 'Legacy transcript');
                INSERT INTO action_items (note_id, task_text) VALUES ('legacy-1', 'Follow up');
            """)
            conn.commit()
            conn.close()

            migrated_vault = SqliteVault(legacy_path)
            loaded = migrated_vault.get_note("legacy-1")
            self.assertIsNotNone(loaded)
            self.assertEqual(loaded.title, "Old Note")
            self.assertEqual(loaded.action_items[0].text, "Follow up")

            # Inject corrupt metadata_json and both Z-suffixed and invalid timestamps
            with migrated_vault._get_connection() as c:
                c.execute(
                    "UPDATE notes SET metadata_json = ?, created_at = ? WHERE id = ?",
                    ("{bad json", "2026-12-01T09:30:00Z", "legacy-1"),
                )
            z_note = migrated_vault.get_note("legacy-1")
            self.assertEqual(z_note.metadata, {})
            self.assertEqual(z_note.created_at.year, 2026)

            with migrated_vault._get_connection() as c:
                c.execute(
                    "UPDATE notes SET metadata_json = ?, created_at = ? WHERE id = ?",
                    ("[1, 2]", "not-a-date", "legacy-1"),
                )
            bad_note = migrated_vault.get_note("legacy-1")
            self.assertEqual(bad_note.metadata, {})
            self.assertIsNotNone(bad_note.created_at)
        finally:
            if os.path.exists(legacy_path):
                os.remove(legacy_path)


if __name__ == "__main__":
    unittest.main()
