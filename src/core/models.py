# -*- coding: utf-8 -*-
"""
Core domain data models for Plaud Replica.
Strict type boundaries, minimal indirection, and standard library dataclasses.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


@dataclass
class SpeakerSegment:
    """A single spoken utterance with speaker tag and timestamps."""
    speaker: str
    text: str
    start_sec: float
    end_sec: float
    confidence: float = 1.0


@dataclass
class Transcript:
    """Spoken audio transcription and metadata."""
    id: str
    text: str
    language: str  # "hu", "en", "de", "es"
    created_at: datetime = field(default_factory=utc_now)
    duration_sec: float = 0.0
    segments: List[SpeakerSegment] = field(default_factory=list)
    audio_file_path: Optional[str] = None


@dataclass
class ActionItem:
    """An extracted task, commitment, or deadline."""
    text: str
    owner: Optional[str] = None
    deadline: Optional[str] = None
    priority: str = "NORMAL"  # "CRITICAL", "FINAL", "NORMAL"
    completed: bool = False


@dataclass
class ExtractionResult:
    """Output of algorithmic extraction pipeline with resource profiling."""
    sample_id: str
    language: str
    latency_ms: float
    ram_rss_mb: float
    ram_delta_mb: float
    cpu_percent: float
    extracted_actions: List[str]
    action_item_accuracy: float
    mindmap_markdown: str
    keywords: List[str]
    method: str = "Algorithmic (Zero-LLM)"


@dataclass
class Note:
    """Comprehensive synthesized reflection note."""
    id: str
    title: str
    language: str
    category: str
    created_at: datetime = field(default_factory=utc_now)
    transcript: str = ""
    summary: str = ""
    action_items: List[ActionItem] = field(default_factory=list)
    mindmap_markdown: str = ""
    infographic_svg: Optional[str] = None
    audio_path: Optional[str] = None
    tags: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
