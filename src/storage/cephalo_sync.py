# -*- coding: utf-8 -*-
"""
Cephalo Second Brain integration for VoxVault.
Syncs notes, reflections, and extracted commitments to ~/Cephalo (or CEPHALO_ROOT).
"""

import json
import os
import re
import shutil
import subprocess
from datetime import datetime
from typing import Any, Dict, List, Optional

from src.core.models import Note


class CephaloSync:
    """Bridges VoxVault local vault with Cephalo cognitive coprocessor."""

    def __init__(self, cephalo_root: Optional[str] = None) -> None:
        self.cephalo_root = cephalo_root or os.environ.get("CEPHALO_ROOT") or os.path.expanduser("~/Cephalo")
        self.cephalo_cli = shutil.which("cephalo") or "/usr/local/bin/cephalo"

    def is_cephalo_available(self) -> bool:
        """Checks if Cephalo directory is mounted."""
        return os.path.exists(self.cephalo_root)

    def record_to_cephalo_memory(self, content: str, category: str = "daily_reflection") -> bool:
        """Invokes cephalo record CLI to store a memory or decision in vector memory."""
        if not shutil.which("cephalo"):
            return False
        cmd = ["cephalo", "record", "--category", category, "--source", "voxvault", "--", content]
        try:
            res = subprocess.run(cmd, capture_output=True, text=True, check=True)
            return res.returncode == 0
        except Exception:
            return False

    def export_note_to_markdown(self, note: Note, target_dir: Optional[str] = None) -> str:
        """Formats a Note into Cephalo-compatible Markdown file with YAML frontmatter."""
        out_dir = target_dir or os.path.join(self.cephalo_root, "vault", "reflections")
        os.makedirs(out_dir, exist_ok=True)
        safe_id = re.sub(r"[^A-Za-z0-9_-]+", "_", str(note.id)).strip("_-") or "note"
        fname = f"{note.created_at.strftime('%Y-%m-%d')}_{safe_id}.md"
        out_path = os.path.join(out_dir, fname)
        real_dir = os.path.realpath(out_dir)
        real_out = os.path.realpath(out_path)
        if not real_out.startswith(real_dir + os.sep):
            raise ValueError(f"Unsafe note export path: {out_path}")

        lines = [
            "---",
            f"id: {json.dumps(str(note.id), ensure_ascii=False)}",
            f"title: {json.dumps(str(note.title), ensure_ascii=False)}",
            f"language: {json.dumps(str(note.language), ensure_ascii=False)}",
            f"category: {json.dumps(str(note.category), ensure_ascii=False)}",
            f"created_at: {json.dumps(note.created_at.isoformat(), ensure_ascii=False)}",
            "source: \"voxvault\"",
            "tags: [\"voxvault\", \"audio_reflection\", \"offline_note\"]",
            "---",
            "",
            f"# {note.title}",
            "",
            f"> 🎙️ **Category:** {note.category} | **Language:** {note.language.upper()} | **Date:** {note.created_at.strftime('%Y-%m-%d %H:%M')}",
            "",
            "## 📝 Transcript",
            "",
            note.transcript.strip(),
            "",
            "## 🎯 Action Items & Commitments",
            ""
        ]

        if note.action_items:
            for item in note.action_items:
                dl = f" (Deadline: {item.deadline})" if item.deadline else ""
                owner = f" [{item.owner}]" if item.owner else ""
                lines.append(f"- [ ] **{item.text}**{owner}{dl}")
        else:
            lines.append("_No explicit action items detected._")

        lines.extend([
            "",
            "## 🧠 Mindmap Markdown",
            "",
            "```markdown",
            note.mindmap_markdown.strip(),
            "```",
            ""
        ])

        with open(out_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

        return out_path
