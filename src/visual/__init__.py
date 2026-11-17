# -*- coding: utf-8 -*-
"""Visual synthesis and infographic layout engines for Plaud Replica."""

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
]
