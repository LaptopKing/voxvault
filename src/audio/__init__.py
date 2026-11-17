# -*- coding: utf-8 -*-
"""Audio capture, VAD silence detection, and local STT interfaces for Plaud Replica."""

from src.audio.vad import BaseVAD, EnergyVAD
from src.audio.buffer import AudioRingBuffer, OpusChunker
from src.audio.stt import BaseSTTEngine, WhisperCppSTT, MockSTT

__all__ = [
    "BaseVAD",
    "EnergyVAD",
    "AudioRingBuffer",
    "OpusChunker",
    "BaseSTTEngine",
    "WhisperCppSTT",
    "MockSTT",
]
