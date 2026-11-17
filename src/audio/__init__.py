# -*- coding: utf-8 -*-
"""Audio capture, VAD silence detection, Opus compression, and local STT for Plaud Replica."""

from src.audio.vad import (
    BaseVAD,
    EnergyVAD,
    VADState,
    IDLE,
    SPEECH_ACTIVE,
    SILENCE_RUNNING,
    SPEECH_SEGMENT_COMPLETE,
)
from src.audio.buffer import AudioRingBuffer, OpusChunker, get_ffmpeg_path
from src.audio.stt import (
    BaseSTTEngine,
    DeterministicSTT,
    MockSTT,
    WhisperCppSTT,
    DEFAULT_MULTILINGUAL_TRANSCRIPTS,
)
from src.audio.pipeline import AudioIngestionPipeline

__all__ = [
    "BaseVAD",
    "EnergyVAD",
    "VADState",
    "IDLE",
    "SPEECH_ACTIVE",
    "SILENCE_RUNNING",
    "SPEECH_SEGMENT_COMPLETE",
    "AudioRingBuffer",
    "OpusChunker",
    "get_ffmpeg_path",
    "BaseSTTEngine",
    "DeterministicSTT",
    "MockSTT",
    "WhisperCppSTT",
    "DEFAULT_MULTILINGUAL_TRANSCRIPTS",
    "AudioIngestionPipeline",
]
