# -*- coding: utf-8 -*-
"""Core data models and algorithmic extraction engine for Plaud Replica."""

from src.core.models import (
    ActionItem,
    ExtractionResult,
    Note,
    SpeakerSegment,
    Transcript,
)
from src.core.algorithmic_extractor import (
    AlgorithmicPipeline,
    extract_summary,
)

__all__ = [
    "ActionItem",
    "ExtractionResult",
    "Note",
    "SpeakerSegment",
    "Transcript",
    "AlgorithmicPipeline",
    "extract_summary",
]
