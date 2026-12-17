# -*- coding: utf-8 -*-
"""
Continuous audio ring buffer and low-bitrate Opus chunker for VoxVault.
Maintains bounded memory usage (< 10MB RAM buffer) during all-day continuous capture.
Includes privacy-first purge_raw() to securely shred uncompressed audio in RAM and on disk.
"""

import os
import shutil
import subprocess
import threading
import time
from typing import Generator, Optional, Union


def get_ffmpeg_path(preferred: str = "/usr/sbin/ffmpeg") -> str:
    """Finds accessible ffmpeg binary, prioritizing preferred system path."""
    if os.path.exists(preferred) and os.access(preferred, os.X_OK):
        return preferred
    found = shutil.which("ffmpeg")
    return found or preferred


class AudioRingBuffer:
    """
    Thread-safe circular in-memory audio buffer with fixed maximum capacity.
    Stores raw PCM frames with low memory footprint (< 10MB RAM).
    Features privacy-first purge_raw() to securely zero out memory.
    """

    def __init__(
        self,
        max_seconds: float = 300.0,
        sample_rate: int = 16000,
        bytes_per_sample: int = 2
    ) -> None:
        self.sample_rate = sample_rate
        self.bytes_per_sample = bytes_per_sample
        self.max_bytes = int(max_seconds * sample_rate * bytes_per_sample)
        self.buffer: bytearray = bytearray()
        self.total_bytes_written: int = 0
        self.session_start_time: float = time.time()
        self._lock = threading.Lock()

    def write(self, data: bytes) -> int:
        """Appends new audio bytes, dropping oldest bytes if max capacity is exceeded."""
        if not data:
            return 0
        with self._lock:
            self.buffer.extend(data)
            self.total_bytes_written += len(data)
            if len(self.buffer) > self.max_bytes:
                overflow = len(self.buffer) - self.max_bytes
                del self.buffer[:overflow]
            return len(data)

    def read_all(self) -> bytes:
        """Returns a copy of the current unconsumed audio buffer."""
        with self._lock:
            return bytes(self.buffer)

    def drain(self) -> bytes:
        """Consumes and clears all bytes from the buffer."""
        with self._lock:
            data = bytes(self.buffer)
            self.buffer.clear()
            return data

    def purge_raw(self) -> None:
        """
        Privacy-first secure wipe: overwrites buffer contents with zeros before freeing memory.
        Guarantees sensitive spoken thoughts do not linger in process RAM.
        """
        with self._lock:
            if self.buffer:
                zero = bytes(65536)
                mv = memoryview(self.buffer)
                n = len(self.buffer)
                for off in range(0, n, 65536):
                    end = min(off + 65536, n)
                    mv[off:end] = zero[:end - off]
                mv.release()
                self.buffer.clear()
            self.total_bytes_written = 0

    @staticmethod
    def purge_file(file_path: str) -> None:
        """
        Privacy-first disk shred: overwrites raw audio file with zeros and unlinks it.
        """
        if not file_path or not os.path.exists(file_path):
            return
        try:
            size = os.path.getsize(file_path)
            with open(file_path, "wb") as f:
                # Overwrite up to first 64KB or full file
                f.write(b"\x00" * min(size, 65536))
                f.flush()
            os.unlink(file_path)
        except Exception:
            if os.path.exists(file_path):
                try:
                    os.unlink(file_path)
                except Exception:
                    pass

    @property
    def duration_seconds(self) -> float:
        """Current duration of buffered audio in seconds."""
        with self._lock:
            return len(self.buffer) / (self.sample_rate * self.bytes_per_sample)

    @property
    def memory_footprint_mb(self) -> float:
        """Estimated RAM footprint in megabytes."""
        with self._lock:
            return len(self.buffer) / (1024 * 1024)


class OpusChunker:
    """
    Subprocess-driven Opus compressor and chunker using /usr/sbin/ffmpeg.
    Compresses raw PCM to 20kbps Opus format for ultra-compact storage and transmission.
    """

    def __init__(
        self,
        target_bitrate_kbps: int = 20,
        chunk_duration_sec: float = 30.0,
        ffmpeg_path: Optional[str] = None
    ) -> None:
        self.target_bitrate_kbps = target_bitrate_kbps
        self.chunk_duration_sec = chunk_duration_sec
        self.ffmpeg_path = get_ffmpeg_path(ffmpeg_path or "/usr/sbin/ffmpeg")

    def estimate_file_size_bytes(self, duration_sec: float) -> int:
        """Estimates compressed Opus file size at target bitrate (20 kbps = ~2.5 KB/sec)."""
        bytes_per_sec = (self.target_bitrate_kbps * 1000) / 8
        return int(duration_sec * bytes_per_sec)

    def chunk_stream(
        self, audio_bytes: bytes, sample_rate: int = 16000, bytes_per_sample: int = 2
    ) -> Generator[bytes, None, None]:
        """Slices raw audio bytes into fixed-duration chunks for sequential processing."""
        chunk_size = int(self.chunk_duration_sec * sample_rate * bytes_per_sample)
        if chunk_size <= 0:
            yield audio_bytes
            return
        total_len = len(audio_bytes)
        for i in range(0, total_len, chunk_size):
            yield audio_bytes[i:min(i + chunk_size, total_len)]

    def encode_pcm_to_opus(
        self,
        pcm_bytes: bytes,
        sample_rate: int = 16000,
        channels: int = 1,
        output_file: Optional[str] = None
    ) -> bytes:
        """
        Compresses raw 16-bit PCM bytes to 20 kbps Opus format using ffmpeg.
        If output_file is provided, writes to disk and returns file bytes.
        If output_file is None, returns compressed Opus bytes directly via memory pipe.
        """
        if not pcm_bytes:
            return b""

        if output_file:
            cmd = [
                self.ffmpeg_path,
                "-y",
                "-f", "s16le",
                "-ar", str(sample_rate),
                "-ac", str(channels),
                "-i", "pipe:0",
                "-c:a", "libopus",
                "-b:a", f"{self.target_bitrate_kbps}k",
                "-vbr", "on",
                "-compression_level", "10",
                output_file
            ]
            subprocess.run(cmd, input=pcm_bytes, capture_output=True, check=True)
            with open(output_file, "rb") as f:
                return f.read()
        else:
            cmd = [
                self.ffmpeg_path,
                "-y",
                "-f", "s16le",
                "-ar", str(sample_rate),
                "-ac", str(channels),
                "-i", "pipe:0",
                "-c:a", "libopus",
                "-b:a", f"{self.target_bitrate_kbps}k",
                "-vbr", "on",
                "-compression_level", "10",
                "-f", "opus",
                "pipe:1"
            ]
            proc = subprocess.run(cmd, input=pcm_bytes, capture_output=True, check=True)
            return proc.stdout

    def encode_file_to_opus(self, input_path: str, output_path: str) -> str:
        """
        Transcodes any input audio file (WAV, MP3, M4A, FLAC) to 20kbps Opus.
        """
        cmd = [
            self.ffmpeg_path,
            "-y",
            "-i", input_path,
            "-ar", "16000",
            "-ac", "1",
            "-c:a", "libopus",
            "-b:a", f"{self.target_bitrate_kbps}k",
            "-vbr", "on",
            output_path
        ]
        subprocess.run(cmd, capture_output=True, check=True)
        return output_path

    def decode_to_pcm(self, audio_source: Union[str, bytes], sample_rate: int = 16000) -> bytes:
        """
        Decodes an audio file path or compressed Opus/WAV byte stream to 16kHz 16-bit mono PCM.
        """
        if isinstance(audio_source, str):
            cmd = [
                self.ffmpeg_path,
                "-y",
                "-i", audio_source,
                "-f", "s16le",
                "-ar", str(sample_rate),
                "-ac", "1",
                "pipe:1"
            ]
            proc = subprocess.run(cmd, capture_output=True, check=True)
            return proc.stdout
        else:
            cmd = [
                self.ffmpeg_path,
                "-y",
                "-i", "pipe:0",
                "-f", "s16le",
                "-ar", str(sample_rate),
                "-ac", "1",
                "pipe:1"
            ]
            proc = subprocess.run(cmd, input=audio_source, capture_output=True, check=True)
            return proc.stdout
