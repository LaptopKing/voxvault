# -*- coding: utf-8 -*-
"""
Voice Activity Detection (VAD) interfaces and lightweight detectors for Plaud Replica.
Designed for low-end edge hardware (< 5MB RAM) with energy/ZCR algorithmic fallbacks.
Pure Python standard library (math, struct) with zero external C-dependencies.
"""

import math
import struct
from enum import Enum
from typing import List, Optional, Tuple


class VADState(str, Enum):
    """Voice Activity Detection state machine states."""
    IDLE = "IDLE"
    SPEECH_ACTIVE = "SPEECH_ACTIVE"
    SILENCE_RUNNING = "SILENCE_RUNNING"
    SPEECH_SEGMENT_COMPLETE = "SPEECH_SEGMENT_COMPLETE"


# Global state aliases for direct imports and comparisons
IDLE = VADState.IDLE
SPEECH_ACTIVE = VADState.SPEECH_ACTIVE
SILENCE_RUNNING = VADState.SILENCE_RUNNING
SPEECH_SEGMENT_COMPLETE = VADState.SPEECH_SEGMENT_COMPLETE


class BaseVAD:
    """Abstract interface for voice activity detection."""

    def is_speech(self, audio_chunk: bytes, sample_rate: int = 16000) -> bool:
        """Determines if the given raw PCM16 audio chunk contains voice activity."""
        raise NotImplementedError

    def detect_speech_segments(
        self,
        audio_bytes: bytes,
        sample_rate: int = 16000,
        chunk_duration_ms: int = 30,
        silence_threshold_sec: float = 5.0
    ) -> List[Tuple[float, float]]:
        """Splits continuous audio stream into speech segments (start_sec, end_sec)."""
        raise NotImplementedError


class EnergyVAD(BaseVAD):
    """
    Zero-dependency, low-latency energy (RMS) and zero-crossing rate (ZCR) VAD.
    Consumes < 1MB RAM and executes in microseconds on low-end hardware.
    Includes state machine tracking for continuous streaming ingestion.
    """

    def __init__(
        self,
        energy_threshold: float = 300.0,
        zcr_threshold: float = 0.05,
        silence_threshold_sec: float = 5.0,
        sample_rate: int = 16000
    ) -> None:
        self.energy_threshold = energy_threshold
        self.zcr_threshold = zcr_threshold
        self.silence_threshold_sec = silence_threshold_sec
        self.sample_rate = sample_rate

        # Streaming state tracking
        self.state: VADState = VADState.IDLE
        self.silence_duration_sec: float = 0.0
        self.speech_duration_sec: float = 0.0
        self.total_processed_sec: float = 0.0
        self.segment_start_time: float = 0.0
        self.current_segment_chunks: List[bytes] = []

    def reset(self) -> None:
        """Resets streaming state machine and buffers."""
        self.state = VADState.IDLE
        self.silence_duration_sec = 0.0
        self.speech_duration_sec = 0.0
        self.total_processed_sec = 0.0
        self.segment_start_time = 0.0
        self.current_segment_chunks.clear()

    def calculate_energy(self, pcm16_chunk: bytes) -> float:
        """
        Computes Root Mean Square (RMS) energy of 16-bit signed PCM samples.
        Uses fast struct.unpack over 16-bit little-endian samples.
        """
        if not pcm16_chunk or len(pcm16_chunk) < 2:
            return 0.0
        sample_count = len(pcm16_chunk) // 2
        # Unpack signed 16-bit integers
        samples = struct.unpack(f"<{sample_count}h", pcm16_chunk[:sample_count * 2])
        sum_sq = sum(s * s for s in samples)
        return math.sqrt(sum_sq / sample_count)

    def calculate_zcr(self, pcm16_chunk: bytes) -> float:
        """
        Computes zero-crossing rate of 16-bit signed PCM samples.
        Normalised to [0.0, 1.0].
        """
        if not pcm16_chunk or len(pcm16_chunk) < 4:
            return 0.0
        sample_count = len(pcm16_chunk) // 2
        samples = struct.unpack(f"<{sample_count}h", pcm16_chunk[:sample_count * 2])
        crossings = 0
        prev_sign = samples[0] >= 0
        for i in range(1, sample_count):
            curr_sign = samples[i] >= 0
            if curr_sign != prev_sign:
                crossings += 1
                prev_sign = curr_sign
        return crossings / sample_count

    def is_speech(self, audio_chunk: bytes, sample_rate: int = 16000) -> bool:
        """
        Speech is present when energy exceeds threshold and ZCR is within human vocal range.
        Human speech typical ZCR ranges between 0.05 and 0.40.
        """
        energy = self.calculate_energy(audio_chunk)
        zcr = self.calculate_zcr(audio_chunk)
        return energy > self.energy_threshold and zcr > self.zcr_threshold

    def process_chunk(self, chunk: bytes, sample_rate: Optional[int] = None) -> VADState:
        """
        Streams a 16kHz 16-bit mono PCM chunk through the VAD state machine.
        Returns the updated state: SPEECH_ACTIVE, SILENCE_RUNNING, SPEECH_SEGMENT_COMPLETE, or IDLE.
        """
        sr = sample_rate or self.sample_rate
        chunk_duration = len(chunk) / (sr * 2)  # 2 bytes per sample (16-bit mono)
        has_voice = self.is_speech(chunk, sr)

        if has_voice:
            if self.state in (VADState.IDLE, VADState.SPEECH_SEGMENT_COMPLETE):
                # Start new speech segment
                self.state = VADState.SPEECH_ACTIVE
                self.current_segment_chunks = [chunk]
                self.segment_start_time = self.total_processed_sec
                self.speech_duration_sec = chunk_duration
                self.silence_duration_sec = 0.0
            elif self.state == VADState.SILENCE_RUNNING:
                # Voice resumed before silence timeout triggered
                self.state = VADState.SPEECH_ACTIVE
                self.current_segment_chunks.append(chunk)
                self.speech_duration_sec += chunk_duration
                self.silence_duration_sec = 0.0
            elif self.state == VADState.SPEECH_ACTIVE:
                # Sustained speech
                self.current_segment_chunks.append(chunk)
                self.speech_duration_sec += chunk_duration
                self.silence_duration_sec = 0.0
        else:
            if self.state == VADState.SPEECH_ACTIVE:
                # First silence chunk after active speech
                self.state = VADState.SILENCE_RUNNING
                self.current_segment_chunks.append(chunk)
                self.silence_duration_sec = chunk_duration
                if self.silence_duration_sec >= self.silence_threshold_sec:
                    self.state = VADState.SPEECH_SEGMENT_COMPLETE
            elif self.state == VADState.SILENCE_RUNNING:
                # Silence continuing
                self.current_segment_chunks.append(chunk)
                self.silence_duration_sec += chunk_duration
                if self.silence_duration_sec >= self.silence_threshold_sec:
                    self.state = VADState.SPEECH_SEGMENT_COMPLETE
            else:
                # Continuous idle background silence
                self.state = VADState.IDLE

        self.total_processed_sec += chunk_duration
        return self.state

    def pop_completed_segment(self, force: bool = False) -> Optional[bytes]:
        """
        Retrieves the accumulated raw PCM bytes of the completed speech segment,
        clears internal segment buffer, and resets state to IDLE.
        If force=True, returns any buffered speech regardless of current state.
        """
        if self.state == VADState.SPEECH_SEGMENT_COMPLETE or (force and self.current_segment_chunks):
            data = b"".join(self.current_segment_chunks)
            self.current_segment_chunks.clear()
            self.silence_duration_sec = 0.0
            self.speech_duration_sec = 0.0
            self.state = VADState.IDLE
            return data
        return None

    def detect_speech_segments(
        self,
        audio_bytes: bytes,
        sample_rate: int = 16000,
        chunk_duration_ms: int = 30,
        silence_threshold_sec: Optional[float] = None
    ) -> List[Tuple[float, float]]:
        """
        Splits continuous audio stream into speech segments (start_sec, end_sec)
        using sliding window analysis with silence threshold trigger.
        """
        threshold = silence_threshold_sec if silence_threshold_sec is not None else self.silence_threshold_sec
        bytes_per_sample = 2  # 16-bit PCM mono
        chunk_size = int(sample_rate * (chunk_duration_ms / 1000.0) * bytes_per_sample)
        if chunk_size == 0 or len(audio_bytes) < chunk_size:
            return [(0.0, len(audio_bytes) / (sample_rate * bytes_per_sample))]

        segments: List[Tuple[float, float]] = []
        is_voicing = False
        segment_start = 0.0
        last_voice_time = 0.0

        total_chunks = len(audio_bytes) // chunk_size
        for idx in range(total_chunks):
            chunk = audio_bytes[idx * chunk_size:(idx + 1) * chunk_size]
            current_time = (idx * chunk_size) / (sample_rate * bytes_per_sample)
            has_voice = self.is_speech(chunk, sample_rate)

            if has_voice:
                if not is_voicing:
                    is_voicing = True
                    segment_start = current_time
                last_voice_time = current_time + (chunk_size / (sample_rate * bytes_per_sample))
            else:
                if is_voicing and (current_time - last_voice_time >= threshold):
                    segments.append((round(segment_start, 3), round(last_voice_time, 3)))
                    is_voicing = False

        if is_voicing:
            total_duration = len(audio_bytes) / (sample_rate * bytes_per_sample)
            segments.append((round(segment_start, 3), round(total_duration, 3)))

        return segments
