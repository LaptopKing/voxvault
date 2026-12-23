# -*- coding: utf-8 -*-
"""Visual synthesis and infographic layout engines for VoxVault."""

from src.visual.bright_hybrid_engine import BrightInfographicEngine, export_bright_scenarios
from src.visual.scenarios import SCENARIO_DATA
from src.visual.svg_utils import (
    SvgPalette,
    render_bento_card,
    render_cubic_conduit,
    render_pill,
    render_avatar,
)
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
from src.visual.transcript_adapter import build_infographic_data, synthesize_from_text

__all__ = [
    "BrightInfographicEngine",
    "export_bright_scenarios",
    "SCENARIO_DATA",
    "SvgPalette",
    "render_bento_card",
    "render_cubic_conduit",
    "render_pill",
    "render_avatar",
    "BaseInfographicTemplate",
    "ClientMeetingTemplate",
    "LoudThinkingTemplate",
    "OneOnOneTemplate",
    "SprintPlanningTemplate",
    "TemplateFactory",
    "TemplateEngine",
    "escape_xml",
    "build_infographic_data",
    "synthesize_from_text",
]
