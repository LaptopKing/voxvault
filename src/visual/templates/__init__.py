# -*- coding: utf-8 -*-
"""Specialized Infographic Templates Package for Plaud Replica."""

from .base import BaseInfographicTemplate, escape_xml
from .client_meeting import ClientMeetingTemplate
from .loud_thinking import LoudThinkingTemplate
from .one_on_one import OneOnOneTemplate
from .sprint_planning import SprintPlanningTemplate
from .factory import TemplateFactory, TemplateEngine

__all__ = [
    "BaseInfographicTemplate",
    "escape_xml",
    "ClientMeetingTemplate",
    "LoudThinkingTemplate",
    "OneOnOneTemplate",
    "SprintPlanningTemplate",
    "TemplateFactory",
    "TemplateEngine",
]
