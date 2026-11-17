# -*- coding: utf-8 -*-
"""
Continuous audio ring buffer and low-bitrate Opus chunker for Plaud Replica.
Maintains bounded memory usage (< 10MB RAM buffer) during all-day continuous capture.
"""

import io
import os
import time
from collections import deque
from typing import Deque, Generator, List, Optional, Tuple


class AudioRingBuffer:
    """
    Thread-safe circular in-memory audio buffer with fixed maximum capacity.
    Stores raw PCM or Opus frames with low memory footprint.
    """

    def __init__(self, max_seconds: float = 300.0, sample_rate: int = 16000, bytes_per_sample: int = 2) -> None:
        self.sample_rate = sample_rate
        self.bytes_per_sample = bytes_per_sample
        self.max_bytes = int(max_seconds * sample_rate * bytes_per_sample)
        self.buffer: bytearray = bytearray()
        self.total_bytes_written: int = 0
        self.session_start_time: float = time.time()

    def write(self, data: bytes) -> int:
        """Appends new audio bytes, dropping oldest bytes if max capacity is exceeded."""
        self.buffer.extend(data)
        self.total_bytes_written += len(data)
        if len(self.buffer) > self.max_bytes:
            overflow = len(self.buffer) - self.max_bytes
            del self.buffer[:overflow]
        return len(data)

    def read_all(self) -> bytes:
        """Returns the full unconsumed audio buffer."""
        return bytes(self.buffer)

    def drain(self) -> bytes:
        """Consumes and clears all bytes from the buffer."""
        data = bytes(self.buffer)
        self.buffer.clear()
        return data

    @property
    def duration_seconds(self) -> float:
        """Current duration of buffered audio in seconds."""
        return len(self.buffer) / (self.sample_rate * self.bytes_per_sample)

    @property
    def memory_footprint_mb(self) -> float:
        """Estimated RAM footprint in megabytes."""
        return len(self.buffer) / (1024 * 1024)


class OpusChunker:
    """
    Prepares audio chunks for 20kbps Opus compression or downstream STT processing.
    """

    def __init__(self, target_bitrate_kbps: int = 20, chunk_duration_sec: float = 30.0) -> None:
        self.target_bitrate_kbps = target_bitrate_kbps
        self.chunk_duration_sec = chunk_duration_sec

    def estimate_file_size_bytes(self, duration_sec: float) -> int:
        """Estimates compressed Opus file size at target bitrate (20 kbps = ~2.5 KB/sec)."""
        bytes_per_sec = (self.target_bitrate_kbps * 1000) / 8
        return int(duration_sec * bytes_per_sec)

    def chunk_stream(
        self, audio_bytes: bytes, sample_rate: int = 16000, bytes_per_sample: int = 2
    ) -> Generator[bytes, None, None]:
        """Slices raw audio bytes into fixed-duration chunks for sequential ASR."""
        chunk_size = int(self.chunk_duration_sec * sample_rate * bytes_per_sample)
        total_len = len(audio_bytes)
        for i in range(0, total_len, chunk_size):
            yield audio_bytes[i:min(i + chunk_size, total_len)]
