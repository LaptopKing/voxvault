# -*- coding: utf-8 -*-
"""Security hardening tests for CephaloSync and TemplateFactory."""

import os
import tempfile
import unittest
from unittest import mock

from src.core.models import Note
from src.storage.cephalo_sync import CephaloSync
from src.visual.templates.factory import TemplateEngine


class TestSecurityHardening(unittest.TestCase):
    def test_export_note_to_markdown_escapes_yaml_frontmatter(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            sync = CephaloSync(cephalo_root=tmp)
            note = Note(
                id="note-1",
                title='Evil "title"\n---\ninjected: true',
                language="en",
                category='cat\n"break"',
                transcript="Hello world.",
            )
            out_path = sync.export_note_to_markdown(note, target_dir=tmp)
            with open(out_path, "r", encoding="utf-8") as f:
                content = f.read()
            frontmatter = content.split("---\n", 2)[1]
            self.assertNotIn("\ninjected: true", frontmatter)
            self.assertIn(r'\"title\"\n---\ninjected: true', frontmatter)

    def test_record_to_cephalo_memory_uses_end_of_options_marker(self) -> None:
        sync = CephaloSync()
        with mock.patch("src.storage.cephalo_sync.shutil.which", return_value="/usr/local/bin/cephalo"), \
             mock.patch("src.storage.cephalo_sync.subprocess.run") as mock_run:
            mock_run.return_value = mock.Mock(returncode=0)
            ok = sync.record_to_cephalo_memory("--malicious-flag", category="test")
            self.assertTrue(ok)
            cmd = mock_run.call_args[0][0]
            self.assertEqual(cmd[-2:], ["--", "--malicious-flag"])

    def test_export_png_no_temp_leak_when_firefox_missing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            png_path = os.path.join(tmp, "out.png")
            with mock.patch("src.visual.templates.factory.shutil.which", return_value=None), \
                 mock.patch("src.visual.templates.factory.os.path.exists", return_value=False):
                res = TemplateEngine.export_png("<svg></svg>", png_path)
            self.assertIsNone(res)
            self.assertFalse(os.path.exists(png_path + ".render.html"))

    def test_export_png_uses_private_temp_profile_dir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            png_path = os.path.join(tmp, "out.png")
            with mock.patch("src.visual.templates.factory.shutil.which", return_value="/usr/bin/firefox"), \
                 mock.patch("src.visual.templates.factory.os.path.exists", return_value=True), \
                 mock.patch("src.visual.templates.factory.subprocess.run") as mock_run:
                res = TemplateEngine.export_png("<svg></svg>", png_path)
            self.assertEqual(res, os.path.abspath(png_path))
            cmd = mock_run.call_args[0][0]
            profile_idx = cmd.index("--profile") + 1
            self.assertNotEqual(cmd[profile_idx], "/tmp/fx_profile_voxvault")
            self.assertIn("voxvault_fx_", cmd[profile_idx])


if __name__ == "__main__":
    unittest.main()
