# -*- coding: utf-8 -*-
"""
SVG layout and primitive generation utilities for VoxVault.
Provides reusable components for Bento grids, curved cubic bezier conduits,
badges, shadows, and typography for Track 3 template specializations.
"""

import html
from typing import List, Optional, Tuple, Dict, Any


class SvgPalette:
    """Design-system compliant color tokens for bright infographics."""
    # Background canvases
    CANVAS_WARM_PAPER = "#faf9f5"
    CANVAS_CRISP_SAAS = "#f8fafc"
    CANVAS_PORCELAIN = "#ffffff"
    
    # Text colors
    TEXT_MAIN = "#0f172a"
    TEXT_MUTED = "#64748b"
    TEXT_LIGHT = "#94a3b8"
    
    # Borders
    BORDER_LIGHT = "#e2e8f0"
    BORDER_HIGHLIGHT = "#cbd5e1"
    
    # Jewel-toned accents
    ACCENT_INDIGO = "#4f46e5"
    ACCENT_COBALT = "#2563eb"
    ACCENT_EMERALD = "#10b981"
    ACCENT_AMBER = "#f59e0b"
    ACCENT_CORAL = "#f43f5e"
    ACCENT_CYAN = "#0284c7"
    
    # Pastel card backgrounds
    PASTEL_BLUE = "#eff6ff"
    PASTEL_EMERALD = "#ecfdf5"
    PASTEL_AMBER = "#fffbeb"
    PASTEL_ROSE = "#fff1f2"


def render_cubic_conduit(
    x1: float, y1: float, x2: float, y2: float,
    color: str = SvgPalette.ACCENT_COBALT,
    stroke_width: float = 2.5,
    dashed: bool = False,
    marker_end: Optional[str] = None
) -> str:
    """Generates an organic cubic bezier curve conduit between two points."""
    dx = (x2 - x1) * 0.5
    cx1 = x1 + dx
    cy1 = y1
    cx2 = x2 - dx
    cy2 = y2
    dash_attr = ' stroke-dasharray="4,4"' if dashed else ""
    marker_attr = f' marker-end="url(#{marker_end})"' if marker_end else ""
    return (
        f'<path d="M {x1} {y1} C {cx1} {cy1}, {cx2} {cy2}, {x2} {y2}" '
        f'fill="none" stroke="{color}" stroke-width="{stroke_width}"{dash_attr}{marker_attr}/>'
    )


def render_pill(
    x: float, y: float, text: str,
    bg_color: str, text_color: str,
    font_size: float = 9.0, font_weight: int = 800,
    width: float = 76.0, height: float = 20.0, rx: float = 6.0
) -> str:
    """Renders a rounded pill badge with centered label."""
    cx = x + width / 2.0
    cy = y + height / 2.0 + (font_size * 0.35)
    return (
        f'<g transform="translate({x}, {y})">'
        f'<rect width="{width}" height="{height}" rx="{rx}" fill="{bg_color}"/>'
        f'<text x="{width / 2.0}" y="{height / 2.0 + (font_size * 0.35)}" '
        f'font-size="{font_size}" font-weight="{font_weight}" fill="{text_color}" text-anchor="middle">{html.escape(str(text), quote=True)}</text>'
        f'</g>'
    )


def render_avatar(
    cx: float, cy: float, radius: float,
    initial: str, bg_color: str, text_color: str = "#ffffff"
) -> str:
    """Renders a circular participant avatar badge with initial."""
    return (
        f'<g>'
        f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="{bg_color}"/>'
        f'<text x="{cx}" y="{cy + (radius * 0.38)}" font-size="{radius * 0.9}" '
        f'font-weight="900" fill="{text_color}" text-anchor="middle">{html.escape(str(initial), quote=True)}</text>'
        f'</g>'
    )


def render_bento_card(
    x: float, y: float, width: float, height: float,
    bg_color: str = "#ffffff",
    border_color: str = SvgPalette.BORDER_LIGHT,
    border_width: float = 1.0,
    rx: float = 16.0,
    shadow_filter: str = "softCardShadow"
) -> str:
    """Renders a rounded elevation bento container card with drop shadow."""
    filter_attr = f' filter="url(#{shadow_filter})"' if shadow_filter else ""
    return (
        f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{rx}" '
        f'fill="{bg_color}" stroke="{border_color}" stroke-width="{border_width}"{filter_attr}/>'
    )
