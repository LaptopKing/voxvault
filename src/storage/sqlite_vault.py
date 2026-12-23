# -*- coding: utf-8 -*-
"""
Local SQLite storage vault for VoxVault.
Zero external dependencies, standard library sqlite3 with full-text search capability.
"""

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Generator

from src.core.models import ActionItem, Note


class SqliteVault:
    """Manages persistent local storage of notes, transcripts, and action items."""

    def __init__(self, db_path: str = "voxvault.db") -> None:
        self.db_path = db_path
        self._init_db()

    @contextmanager
    def _get_connection(self) -> Generator[sqlite3.Connection, None, None]:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def _init_db(self) -> None:
        """Create tables if they do not exist."""
        with self._get_connection() as conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS notes (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    language TEXT NOT NULL,
                    category TEXT NOT NULL,
                    transcript TEXT NOT NULL,
                    summary TEXT,
                    mindmap_markdown TEXT,
                    infographic_svg TEXT,
                    audio_path TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    metadata_json TEXT
                );

                CREATE TABLE IF NOT EXISTS action_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    note_id TEXT NOT NULL,
                    task_text TEXT NOT NULL,
                    owner TEXT,
                    deadline TEXT,
                    priority TEXT DEFAULT 'NORMAL',
                    completed INTEGER DEFAULT 0,
                    FOREIGN KEY (note_id) REFERENCES notes(id) ON DELETE CASCADE
                );
            """)
            self._migrate_schema(conn)
            conn.executescript("""
                CREATE INDEX IF NOT EXISTS idx_notes_created_at ON notes(created_at);
                CREATE INDEX IF NOT EXISTS idx_action_items_note_id ON action_items(note_id);
            """)

    def _migrate_schema(self, conn: sqlite3.Connection) -> None:
        """Idempotently add missing columns when opening legacy SQLite vaults."""
        note_cols = {row["name"] for row in conn.execute("PRAGMA table_info(notes)").fetchall()}
        for col, ddl in (
            ("summary", "TEXT"),
            ("mindmap_markdown", "TEXT"),
            ("infographic_svg", "TEXT"),
            ("audio_path", "TEXT"),
            ("created_at", "TIMESTAMP"),
            ("metadata_json", "TEXT"),
        ):
            if col not in note_cols:
                conn.execute(f"ALTER TABLE notes ADD COLUMN {col} {ddl}")

        action_cols = {row["name"] for row in conn.execute("PRAGMA table_info(action_items)").fetchall()}
        for col, ddl in (
            ("owner", "TEXT"),
            ("deadline", "TEXT"),
            ("priority", "TEXT DEFAULT 'NORMAL'"),
            ("completed", "INTEGER DEFAULT 0"),
        ):
            if col not in action_cols:
                conn.execute(f"ALTER TABLE action_items ADD COLUMN {col} {ddl}")

    def save_note(self, note: Note) -> None:
        """Insert or replace a note and its action items."""
        with self._get_connection() as conn:
            conn.execute("""
                INSERT OR REPLACE INTO notes 
                (id, title, language, category, transcript, summary, mindmap_markdown, infographic_svg, audio_path, created_at, metadata_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                note.id,
                note.title,
                note.language,
                note.category,
                note.transcript,
                note.summary,
                note.mindmap_markdown,
                note.infographic_svg,
                note.audio_path,
                note.created_at.isoformat(),
                json.dumps(note.metadata)
            ))

            # Re-insert action items
            conn.execute("DELETE FROM action_items WHERE note_id = ?", (note.id,))
            if note.action_items:
                conn.executemany(
                    """
                    INSERT INTO action_items (note_id, task_text, owner, deadline, priority, completed)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    [
                        (
                            note.id,
                            item.text,
                            item.owner,
                            item.deadline,
                            item.priority,
                            1 if item.completed else 0,
                        )
                        for item in note.action_items
                    ],
                )

    def get_note(self, note_id: str) -> Optional[Note]:
        """Fetch a note by ID."""
        with self._get_connection() as conn:
            row = conn.execute("SELECT * FROM notes WHERE id = ?", (note_id,)).fetchone()
            if not row:
                return None

            action_rows = conn.execute("SELECT * FROM action_items WHERE note_id = ?", (note_id,)).fetchall()
            action_items = [
                ActionItem(
                    text=ar["task_text"],
                    owner=ar["owner"],
                    deadline=ar["deadline"],
                    priority=ar["priority"],
                    completed=bool(ar["completed"])
                )
                for ar in action_rows
            ]

            meta: Dict[str, Any] = {}
            if row["metadata_json"]:
                try:
                    parsed_meta = json.loads(row["metadata_json"])
                    if isinstance(parsed_meta, dict):
                        meta = parsed_meta
                except (ValueError, TypeError):
                    meta = {}

            created = datetime.now(timezone.utc)
            if row["created_at"]:
                try:
                    ts_str = str(row["created_at"]).strip()
                    if ts_str.endswith("Z"):
                        ts_str = ts_str[:-1] + "+00:00"
                    created = datetime.fromisoformat(ts_str)
                except (ValueError, TypeError):
                    created = datetime.now(timezone.utc)

            return Note(
                id=row["id"],
                title=row["title"],
                language=row["language"],
                category=row["category"],
                transcript=row["transcript"],
                summary=row["summary"] or "",
                mindmap_markdown=row["mindmap_markdown"] or "",
                infographic_svg=row["infographic_svg"],
                audio_path=row["audio_path"],
                created_at=created,
                action_items=action_items,
                metadata=meta
            )

    def list_notes(self, limit: int = 50) -> List[Dict[str, Any]]:
        """List recent notes with basic metadata and action item counts."""
        with self._get_connection() as conn:
            rows = conn.execute(
                """
                SELECT n.id, n.title, n.language, n.category, n.created_at,
                       COUNT(a.id) AS action_count
                FROM notes n
                LEFT JOIN action_items a ON a.note_id = n.id
                GROUP BY n.id
                ORDER BY n.created_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
            return [dict(r) for r in rows]

    def search_notes(self, query: str, limit: int = 20) -> List[Dict[str, Any]]:
        """Search notes across title, transcript, summary, category, and action items."""
        clean_q = (query or "").strip()
        if not clean_q:
            return self.list_notes(limit=limit)
        pattern = f"%{clean_q}%"
        with self._get_connection() as conn:
            rows = conn.execute(
                """
                SELECT n.id, n.title, n.language, n.category, n.created_at,
                       COUNT(DISTINCT a.id) AS action_count
                FROM notes n
                LEFT JOIN action_items a ON a.note_id = n.id
                WHERE n.title LIKE ?
                   OR n.transcript LIKE ?
                   OR COALESCE(n.summary, '') LIKE ?
                   OR n.category LIKE ?
                   OR COALESCE(a.task_text, '') LIKE ?
                GROUP BY n.id
                ORDER BY n.created_at DESC
                LIMIT ?
                """,
                (pattern, pattern, pattern, pattern, pattern, limit),
            ).fetchall()
            return [dict(r) for r in rows]

    def delete_note(self, note_id: str) -> bool:
        """Delete a note by ID (cascades to its action_items). Returns True if removed."""
        with self._get_connection() as conn:
            cur = conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
            return cur.rowcount > 0
