# -*- coding: utf-8 -*-
"""
Voice Activity Detection (VAD) interfaces and lightweight detectors for Plaud Replica.
Designed for low-end edge hardware (< 5MB RAM) with energy/ZCR algorithmic fallbacks.
"""

import math
from typing import List, Optional, Tuple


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
        silence_threshold_sec: float = 2.0
    ) -> List[Tuple[float, float]]:
        """Splits continuous audio stream into speech segments (start_sec, end_sec)."""
        raise NotImplementedError


class EnergyVAD(BaseVAD):
    """
    Zero-dependency, low-latency energy and zero-crossing rate VAD.
    Consumes < 1MB RAM and executes in microseconds on low-end hardware.
    """

    def __init__(self, energy_threshold: float = 500.0, zcr_threshold: float = 0.05) -> None:
        self.energy_threshold = energy_threshold
        self.zcr_threshold = zcr_threshold

    def calculate_energy(self, pcm16_chunk: bytes) -> float:
        """Computes Root Mean Square (RMS) energy of 16-bit signed PCM samples."""
        if not pcm16_chunk or len(pcm16_chunk) < 2:
            return 0.0
        sample_count = len(pcm16_chunk) // 2
        sum_sq = 0.0
        for i in range(sample_count):
            sample = int.from_bytes(pcm16_chunk[i * 2:(i + 1) * 2], byteorder="little", signed=True)
            sum_sq += sample * sample
        return math.sqrt(sum_sq / sample_count)

    def calculate_zcr(self, pcm16_chunk: bytes) -> float:
        """Computes zero-crossing rate of 16-bit signed PCM samples."""
        if not pcm16_chunk or len(pcm16_chunk) < 4:
            return 0.0
        sample_count = len(pcm16_chunk) // 2
        crossings = 0
        prev_sign = int.from_bytes(pcm16_chunk[0:2], byteorder="little", signed=True) >= 0
        for i in range(1, sample_count):
            curr_sign = int.from_bytes(pcm16_chunk[i * 2:(i + 1) * 2], byteorder="little", signed=True) >= 0
            if curr_sign != prev_sign:
                crossings += 1
                prev_sign = curr_sign
        return crossings / sample_count

    def is_speech(self, audio_chunk: bytes, sample_rate: int = 16000) -> bool:
        """Speech is present when energy exceeds threshold and ZCR is within human vocal range."""
        energy = self.calculate_energy(audio_chunk)
        zcr = self.calculate_zcr(audio_chunk)
        return energy > self.energy_threshold and zcr > self.zcr_threshold

    def detect_speech_segments(
        self,
        audio_bytes: bytes,
        sample_rate: int = 16000,
        chunk_duration_ms: int = 30,
        silence_threshold_sec: float = 2.0
    ) -> List[Tuple[float, float]]:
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
                last_voice_time = current_time
            else:
                if is_voicing and (current_time - last_voice_time >= silence_threshold_sec):
                    segments.append((segment_start, last_voice_time))
                    is_voicing = False

        if is_voicing:
            total_duration = len(audio_bytes) / (sample_rate * bytes_per_sample)
            segments.append((segment_start, total_duration))

        return segments
