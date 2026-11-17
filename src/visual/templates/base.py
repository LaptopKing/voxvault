# -*- coding: utf-8 -*-
"""
Base Infographic Template and Layout Engine for Plaud Replica.
Strictly adheres to the Bright Bento + Hub-and-Spoke visual synthesis framework:
- Warm paper canvas (#FAF9F5 / #F8FAFC), crisp white cards (#FFFFFF), soft pastel washes.
- Vibrant jewel accents (Indigo #4F46E5, Emerald #10B981, Amber #F59E0B, Coral #F43F5E, Cyan #0284C7).
- Asymmetrical Bento grid with organic curved cubic bezier conduits.
- 3-second cognitive scannability: bold lead-ins, stat pills, participant badges, numbered steps.
"""

from abc import ABC, abstractmethod
import html
from typing import Any, Dict, List, Optional, Tuple


def escape_xml(val: Any) -> str:
    """Safely escapes text for inclusion in SVG XML attributes and text nodes."""
    if val is None:
        return ""
    return html.escape(str(val), quote=True)


class BaseInfographicTemplate(ABC):
    """Abstract base class for specialized bright bento infographic templates."""

    WIDTH: int = 1280
    HEIGHT: int = 800
    CANVAS_BG: str = "#f8fafc"
    FONT_FAMILY: str = "-apple-system, BlinkMacSystemFont, 'Inter', 'Segoe UI', Roboto, sans-serif"

    def __init__(self, template_id: str, template_name: str):
        self.template_id = template_id
        self.template_name = template_name

    def render_defs(self) -> str:
        """Generates standard SVG gradients, drop shadows, markers, and patterns."""
        return """  <defs>
    <!-- Soft Warm Light Gradients -->
    <radialGradient id="canvasGlow" cx="20%" cy="15%" r="85%">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="60%" stop-color="#faf9f5"/>
      <stop offset="100%" stop-color="#f1f5f9"/>
    </radialGradient>

    <linearGradient id="heroBarGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#3b82f6"/>
      <stop offset="100%" stop-color="#6366f1"/>
    </linearGradient>

    <linearGradient id="coralBarGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#f43f5e"/>
      <stop offset="100%" stop-color="#fb7185"/>
    </linearGradient>

    <linearGradient id="cyanBarGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#0284c7"/>
      <stop offset="100%" stop-color="#38bdf8"/>
    </linearGradient>

    <linearGradient id="amberBarGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#d97706"/>
      <stop offset="100%" stop-color="#fbbf24"/>
    </linearGradient>

    <linearGradient id="emeraldBarGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#059669"/>
      <stop offset="100%" stop-color="#34d399"/>
    </linearGradient>

    <linearGradient id="purpleBarGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#7c3aed"/>
      <stop offset="100%" stop-color="#a78bfa"/>
    </linearGradient>

    <!-- Clean Elevation Shadows -->
    <filter id="softCardShadow" x="-8%" y="-6%" width="116%" height="116%">
      <feDropShadow dx="0" dy="6" stdDeviation="10" flood-color="#0f172a" flood-opacity="0.05"/>
      <feDropShadow dx="0" dy="1" stdDeviation="2" flood-color="#0f172a" flood-opacity="0.04"/>
    </filter>

    <filter id="badgeShadow" x="-10%" y="-10%" width="120%" height="120%">
      <feDropShadow dx="0" dy="2" stdDeviation="3" flood-color="#0f172a" flood-opacity="0.06"/>
    </filter>

    <!-- Marker Arrowheads -->
    <marker id="arrowCoral" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto">
      <path d="M 0 1 L 7 4 L 0 7 z" fill="#f43f5e"/>
    </marker>
    <marker id="arrowCyan" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto">
      <path d="M 0 1 L 7 4 L 0 7 z" fill="#0284c7"/>
    </marker>
    <marker id="arrowAmber" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto">
      <path d="M 0 1 L 7 4 L 0 7 z" fill="#d97706"/>
    </marker>
    <marker id="arrowEmerald" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto">
      <path d="M 0 1 L 7 4 L 0 7 z" fill="#059669"/>
    </marker>
    <marker id="arrowIndigo" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto">
      <path d="M 0 1 L 7 4 L 0 7 z" fill="#4f46e5"/>
    </marker>

    <!-- Subtle Dot Matrix -->
    <pattern id="lightGridDots" width="24" height="24" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="0.9" fill="#cbd5e1" opacity="0.6"/>
    </pattern>
  </defs>"""

    def render_canvas_base(self) -> str:
        """Renders ambient glows and paper texture background."""
        return """  <!-- CANVAS BACKGROUND -->
  <rect width="1280" height="800" fill="url(#canvasGlow)"/>
  <rect width="1280" height="800" fill="url(#lightGridDots)"/>
  <circle cx="180" cy="180" r="160" fill="#dbeafe" opacity="0.4" filter="blur(70px)"/>
  <circle cx="680" cy="200" r="150" fill="#ffe4e6" opacity="0.45" filter="blur(70px)"/>
  <circle cx="680" cy="560" r="150" fill="#e0f2fe" opacity="0.45" filter="blur(70px)"/>
  <circle cx="1090" cy="380" r="170" fill="#fef3c7" opacity="0.45" filter="blur(70px)"/>"""

    def render_header(
        self,
        category: str,
        duration: str,
        date_str: str,
        vault_label: str = "Cephalo On-Device",
        category_icon: str = "⚡"
    ) -> str:
        """Renders the top executive header bar."""
        cat_esc = escape_xml(category)
        dur_esc = escape_xml(duration)
        date_esc = escape_xml(date_str)
        vault_esc = escape_xml(vault_label)
        icon_esc = escape_xml(category_icon)
        tmpl_badge = escape_xml(self.template_name.upper())

        return f"""  <!-- TOP HEADER -->
  <g transform="translate(48, 24)">
    <rect x="0" y="0" width="250" height="30" rx="8" fill="#eff6ff" stroke="#bfdbfe" stroke-width="1"/>
    <text x="14" y="20" font-size="11.5" font-weight="800" fill="#1d4ed8" letter-spacing="0.4">{icon_esc} {cat_esc}</text>
    <text x="268" y="20" font-size="12.5" font-weight="600" fill="#64748b">Időtartam: <tspan font-weight="700" fill="#334155">{dur_esc}</tspan> • Dátum: <tspan font-weight="700" fill="#334155">{date_esc}</tspan> • Vault: <tspan font-weight="700" fill="#0284c7">{vault_esc}</tspan></text>
    <rect x="990" y="0" width="242" height="30" rx="8" fill="#f1f5f9" stroke="#cbd5e1" stroke-width="1"/>
    <text x="1111" y="20" font-size="11" font-weight="800" fill="#475569" text-anchor="middle" letter-spacing="0.5">{tmpl_badge}</text>
  </g>"""

    def render_footer(self, tag_note: Optional[str] = None) -> str:
        """Renders the clean privacy footer."""
        note_esc = escape_xml(tag_note or "🔒 100% On-Device Vault • Verified Privacy • Vector-Indexed for Cephalo RAG")
        tmpl_esc = escape_xml(f"CEPHALO • {self.template_name.upper()}")
        return f"""  <!-- FOOTER -->
  <g transform="translate(48, 762)">
    <text x="0" y="14" font-size="11" font-weight="600" fill="#64748b">{note_esc}</text>
    <text x="1184" y="14" font-size="11" font-weight="800" fill="#94a3b8" text-anchor="end">{tmpl_esc}</text>
  </g>"""

    def render_conduit(
        self,
        x1: float, y1: float,
        x2: float, y2: float,
        stroke_color: str,
        marker: str,
        label: str,
        badge_bg: str = "#ffffff",
        badge_stroke: str = "#e2e8f0",
        label_color: str = "#334155",
        badge_w: float = 110,
        badge_h: float = 20,
        badge_offset_x: float = 0,
        badge_offset_y: float = 0,
        dashed: bool = True
    ) -> str:
        """Renders a curved cubic bezier conduit with an elevation center badge."""
        dx = (x2 - x1) * 0.5
        cx1 = x1 + dx
        cy1 = y1
        cx2 = x2 - dx
        cy2 = y2
        mid_x = (x1 + x2) * 0.5 + badge_offset_x
        mid_y = (y1 + y2) * 0.5 + badge_offset_y

        dash_attr = ' stroke-dasharray="5,4"' if dashed else ''
        lbl_esc = escape_xml(label)

        return f"""  <path d="M {x1} {y1} C {cx1} {cy1}, {cx2} {cy2}, {x2} {y2}" fill="none" stroke="{stroke_color}" stroke-width="2.5"{dash_attr} marker-end="url(#{marker})"/>
  <g transform="translate({mid_x}, {mid_y})" filter="url(#badgeShadow)">
    <rect x="-{badge_w/2.0}" y="-{badge_h/2.0}" width="{badge_w}" height="{badge_h}" rx="{badge_h/2.0}" fill="{badge_bg}" stroke="{badge_stroke}" stroke-width="1.5"/>
    <text x="0" y="4" font-size="9" font-weight="800" fill="{label_color}" text-anchor="middle">{lbl_esc}</text>
  </g>"""

    def render_pill(
        self,
        x: float, y: float,
        text: str,
        bg: str,
        text_color: str,
        width: float = 80,
        height: float = 20,
        rx: float = 6,
        font_size: float = 9.5
    ) -> str:
        """Renders a small status pill with centered text."""
        txt_esc = escape_xml(text)
        return (
            f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{rx}" fill="{bg}"/>'
            f'<text x="{x + width/2.0}" y="{y + height/2.0 + (font_size * 0.35)}" '
            f'font-size="{font_size}" font-weight="800" fill="{text_color}" text-anchor="middle">{txt_esc}</text>'
        )

    def render_avatar(
        self,
        cx: float, cy: float,
        radius: float,
        initial: str,
        bg: str,
        text_color: str = "#ffffff"
    ) -> str:
        """Renders an avatar initial badge."""
        init_esc = escape_xml(initial)
        return (
            f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="{bg}"/>'
            f'<text x="{cx}" y="{cy + (radius * 0.38)}" font-size="{radius * 0.9}" '
            f'font-weight="900" fill="{text_color}" text-anchor="middle">{init_esc}</text>'
        )

    @abstractmethod
    def render(self, data: Dict[str, Any]) -> str:
        """Renders the full SVG string for the given scenario dataset."""
        pass
