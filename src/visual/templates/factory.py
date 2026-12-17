# -*- coding: utf-8 -*-
"""
Template Factory and Auto-Selection Engine for VoxVault.
Provides:
- Auto-selection of templates based on transcript metadata, speaker count, and keywords.
- Single interface to render any specialized template.
- Standalone valid SVG and headless PNG export.
"""

import os
import shutil
import subprocess
import tempfile
from typing import Any, Dict, List, Optional, Type, Union

from .base import BaseInfographicTemplate
from .client_meeting import ClientMeetingTemplate
from .loud_thinking import LoudThinkingTemplate
from .one_on_one import OneOnOneTemplate
from .sprint_planning import SprintPlanningTemplate


class TemplateFactory:
    """Registry and factory for specialized infographic templates."""

    _REGISTRY: Dict[str, Type[BaseInfographicTemplate]] = {
        "client_meeting": ClientMeetingTemplate,
        "loud_thinking": LoudThinkingTemplate,
        "one_on_one": OneOnOneTemplate,
        "sprint_planning": SprintPlanningTemplate,
    }

    # Aliases for convenience
    _ALIASES: Dict[str, str] = {
        "client": "client_meeting",
        "meeting": "client_meeting",
        "call": "client_meeting",
        "phone_call": "client_meeting",
        "hu_phone_call": "client_meeting",
        "solo": "loud_thinking",
        "reflection": "loud_thinking",
        "loud": "loud_thinking",
        "hu_loud_thinking": "loud_thinking",
        "1on1": "one_on_one",
        "1-on-1": "one_on_one",
        "oneonone": "one_on_one",
        "feedback": "one_on_one",
        "coaching": "one_on_one",
        "de_brainstorm": "one_on_one",
        "sprint": "sprint_planning",
        "planning": "sprint_planning",
        "scrum": "sprint_planning",
        "agile": "sprint_planning",
        "en_meeting": "sprint_planning",
        "es_search": "client_meeting",
    }

    @classmethod
    def list_templates(cls) -> List[str]:
        """Returns the canonical IDs of all registered templates."""
        return list(cls._REGISTRY.keys())

    @classmethod
    def get_template(cls, template_name: str) -> BaseInfographicTemplate:
        """Instantiates and returns the requested template. Raises ValueError on unknown."""
        key = template_name.lower().strip()
        canonical_key = cls._ALIASES.get(key, key)
        if canonical_key not in cls._REGISTRY:
            available = ", ".join(cls.list_templates())
            raise ValueError(f"Unknown template '{template_name}'. Available: {available}")
        return cls._REGISTRY[canonical_key]()

    @classmethod
    def detect_template(cls, data: Union[Dict[str, Any], Any]) -> str:
        """
        Auto-selects the optimal template based on transcript metadata,
        speaker count, monologue flag, keywords, and title.
        """
        if not isinstance(data, dict):
            # If an object like Note or Transcript, extract attributes
            speaker_count = getattr(data, "speaker_count", None)
            text = (getattr(data, "text", "") or getattr(data, "transcript", "")).lower()
            category = (getattr(data, "category", "") or "").lower()
            keywords = [k.lower() for k in getattr(data, "keywords", [])]
            title = (getattr(data, "title", "") or "").lower()
            participants = getattr(data, "participants", [])
        else:
            text = (data.get("text", "") or data.get("transcript", "") or "").lower()
            category = data.get("category", "").lower()
            keywords = [k.lower() for k in data.get("keywords", [])]
            title = data.get("title", "").lower()
            subtitle = data.get("subtitle", "").lower()
            participants = data.get("participants", [])
            speaker_count = data.get("speaker_count", len(participants))
            monologue = data.get("monologue", False)

        combined_text = f"{title} {category} {text} {' '.join(keywords)}".lower()

        # Rule 1: Solo Loud Thinking & Reflection
        # Triggers: 1 speaker, explicit monologue flag, or solo/loud thinking keywords
        loud_keywords = [
            "loud thinking", "hangos gondolkodás", "monologue", "monológ",
            "reflection", "reflexió", "epiphany", "felismerés", "solo",
            "dilemma", "tradeoff", "trade-off", "jetsam", "soliloquy"
        ]
        if data.get("monologue", False) or (speaker_count == 1 and len(participants) <= 1):
            return "loud_thinking"
        if any(kw in combined_text for kw in loud_keywords):
            return "loud_thinking"

        # Rule 2: 1-on-1 Feedback & Alignment
        # Triggers: 2 speakers with coaching/feedback/alignment/career focus
        one_on_one_keywords = [
            "1-on-1", "1on1", "one-on-one", "feedback", "visszajelzés",
            "coaching", "alignment", "check-in", "személyes", "fejlődés",
            "growth", "mentor", "karrier", "performance", "lead és",
            "direct report", "értékelés"
        ]
        if any(kw in combined_text for kw in one_on_one_keywords):
            return "one_on_one"

        # Rule 3: Sprint Planning & Technical Sync
        # Triggers: agile/sprint/backlog/scrum/enabler/story point/blocker
        sprint_keywords = [
            "sprint", "planning", "backlog", "jira", "scrum", "agile",
            "tervezés", "story point", "story points", "blocker", "blokkoló",
            "deliverable", "tech debt", "enabler", "velocity", "standup",
            "feladatkatalógus", "mvp", "ciklus"
        ]
        if any(kw in combined_text for kw in sprint_keywords):
            return "sprint_planning"

        # Rule 4: Client Meeting / Call (Default for multi-party stakeholder sync)
        return "client_meeting"


class TemplateEngine:
    """Unified engine to render, export, and manage specialized infographic templates."""

    @staticmethod
    def render(
        template_name_or_auto: str,
        data: Dict[str, Any]
    ) -> str:
        """
        Renders an infographic SVG string.
        If template_name_or_auto is 'auto' or empty, auto-selection is used.
        """
        if not template_name_or_auto or template_name_or_auto.lower() in ("auto", "default"):
            template_name = TemplateFactory.detect_template(data)
        else:
            template_name = template_name_or_auto

        template = TemplateFactory.get_template(template_name)
        return template.render(data)

    @staticmethod
    def export_svg(svg_content: str, out_path: str) -> str:
        """Writes SVG content to disk. Ensures parent directories exist."""
        os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(svg_content)
        return os.path.abspath(out_path)

    @staticmethod
    def export_png(
        svg_content: str,
        png_path: str,
        width: int = 1280,
        height: int = 800,
        timeout_sec: int = 15
    ) -> Optional[str]:
        """
        Renders standalone SVG to PNG via headless browser (Firefox).
        Returns absolute PNG path on success, or None on failure.
        """
        firefox_bin = shutil.which("firefox") or "/usr/sbin/firefox"
        if not os.path.exists(firefox_bin):
            print(f"[TemplateEngine] Warning: Firefox not found at {firefox_bin}, skipping PNG render.")
            return None

        os.makedirs(os.path.dirname(os.path.abspath(png_path)), exist_ok=True)
        html_wrapper = (
            f"<!DOCTYPE html><html>"
            f"<body style='margin:0; padding:0; background:#f8fafc; overflow:hidden;'>"
            f"{svg_content}"
            f"</body></html>"
        )

        with tempfile.TemporaryDirectory(prefix="voxvault_fx_") as tmp_dir:
            fx_profile_dir = os.path.join(tmp_dir, "profile")
            os.makedirs(fx_profile_dir, exist_ok=True)
            html_temp_path = os.path.join(tmp_dir, "render.html")
            with open(html_temp_path, "w", encoding="utf-8") as f:
                f.write(html_wrapper)

            cmd = [
                firefox_bin,
                "--headless",
                "--window-size", f"{width},{height}",
                "--profile", fx_profile_dir,
                "--screenshot", os.path.abspath(png_path),
                f"file://{html_temp_path}"
            ]

            try:
                subprocess.run(
                    cmd,
                    check=True,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    timeout=timeout_sec
                )
                return os.path.abspath(png_path)
            except Exception as e:
                print(f"[TemplateEngine] Failed to render PNG with Firefox: {e}")
                return None
