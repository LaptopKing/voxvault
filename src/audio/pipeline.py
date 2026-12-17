# -*- coding: utf-8 -*-
"""
Audio Ingestion Pipeline Coordinator for VoxVault.
Accepts continuous audio files or streaming PCM, executes VAD silence segmentation,
manages ring buffering, encodes to 20kbps Opus, passes to local STT, and guarantees
privacy-first purging of raw uncompressed audio from RAM.
"""

import os
import tempfile
from typing import Iterable, List, Optional, Tuple

from src.audio.buffer import AudioRingBuffer, OpusChunker
from src.audio.stt import BaseSTTEngine, DeterministicSTT, WhisperCppSTT
from src.audio.vad import BaseVAD, EnergyVAD, VADState
from src.core.models import Transcript


class AudioIngestionPipeline:
    """
    End-to-end local audio capture and ingestion pipeline.
    Coordinates VAD, circular buffering, 20kbps Opus compression, and STT inference.
    """

    def __init__(
        self,
        vad: Optional[BaseVAD] = None,
        buffer: Optional[AudioRingBuffer] = None,
        chunker: Optional[OpusChunker] = None,
        stt: Optional[BaseSTTEngine] = None,
        silence_threshold_sec: float = 5.0,
        energy_threshold: float = 300.0,
        zcr_threshold: float = 0.05,
        target_bitrate_kbps: int = 20,
        sample_rate: int = 16000,
        auto_purge_raw: bool = True,
    ) -> None:
        self.sample_rate = sample_rate
        self.silence_threshold_sec = silence_threshold_sec
        self.auto_purge_raw = auto_purge_raw

        self.vad = vad or EnergyVAD(
            energy_threshold=energy_threshold,
            zcr_threshold=zcr_threshold,
            silence_threshold_sec=silence_threshold_sec,
            sample_rate=sample_rate,
        )
        self.buffer = buffer or AudioRingBuffer(
            max_seconds=300.0,
            sample_rate=sample_rate,
            bytes_per_sample=2
        )
        self.chunker = chunker or OpusChunker(
            target_bitrate_kbps=target_bitrate_kbps,
            chunk_duration_sec=30.0
        )
        self.stt = stt or WhisperCppSTT(fallback_to_mock=True)

    def ingest_pcm(
        self,
        pcm_bytes: bytes,
        language: Optional[str] = None,
        output_opus_path: Optional[str] = None,
        source_name: Optional[str] = None
    ) -> Transcript:
        """
        Ingests raw 16kHz 16-bit mono PCM bytes:
        1. Runs VAD speech segment detection.
        2. Buffers in circular memory.
        3. Compresses to 20kbps Opus.
        4. Transcribes via STT engine.
        5. Purges uncompressed raw PCM from memory for privacy.
        """
        if not pcm_bytes:
            return Transcript(
                id=source_name or "empty_audio",
                text="",
                language=language or "en",
                duration_sec=0.0
            )

        duration_sec = len(pcm_bytes) / (self.sample_rate * 2)

        # 1. Segment detection with VAD
        segments = self.vad.detect_speech_segments(
            pcm_bytes,
            sample_rate=self.sample_rate,
            silence_threshold_sec=self.silence_threshold_sec
        )

        # 2. Buffer PCM
        self.buffer.write(pcm_bytes)

        return self._encode_and_transcribe(
            pcm_bytes=pcm_bytes,
            duration_sec=duration_sec,
            language=language,
            output_opus_path=output_opus_path,
            source_name=source_name,
        )

    def _encode_and_transcribe(
        self,
        pcm_bytes: bytes,
        duration_sec: float,
        language: Optional[str] = None,
        output_opus_path: Optional[str] = None,
        source_name: Optional[str] = None,
    ) -> Transcript:
        """Encodes PCM to 20kbps Opus, transcribes via STT, and purges raw buffer if configured."""
        # 3. Encode to 20kbps Opus
        temp_opus_file: Optional[str] = None
        target_audio_path: str = ""

        if output_opus_path:
            target_audio_path = output_opus_path
            self.chunker.encode_pcm_to_opus(
                pcm_bytes,
                sample_rate=self.sample_rate,
                channels=1,
                output_file=output_opus_path
            )
        else:
            with tempfile.NamedTemporaryFile(suffix=".opus", delete=False) as tf:
                temp_opus_file = tf.name
            target_audio_path = temp_opus_file
            self.chunker.encode_pcm_to_opus(
                pcm_bytes,
                sample_rate=self.sample_rate,
                channels=1,
                output_file=temp_opus_file
            )

        # 4. Transcribe via STT
        try:
            transcript = self.stt.transcribe(
                audio_path=target_audio_path,
                language=language
            )
            transcript.duration_sec = round(duration_sec, 2)
            if output_opus_path:
                transcript.audio_file_path = output_opus_path
            elif source_name:
                transcript.id = source_name
        finally:
            # Clean up temporary opus file if created
            if temp_opus_file and os.path.exists(temp_opus_file):
                try:
                    os.unlink(temp_opus_file)
                except Exception:
                    pass

            # 5. Privacy-first purge
            if self.auto_purge_raw:
                self.buffer.purge_raw()

        return transcript

    def ingest_file(
        self,
        audio_path: str,
        language: Optional[str] = None,
        output_opus_path: Optional[str] = None
    ) -> Transcript:
        """
        Decodes any standard audio file (WAV, MP3, M4A, FLAC, Opus) to 16kHz PCM,
        segments voice activity, compresses to 20kbps Opus, and returns Transcript.
        """
        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"Audio file '{audio_path}' does not exist.")

        # Decode directly to 16kHz mono PCM via ffmpeg
        pcm_bytes = self.chunker.decode_to_pcm(audio_path, sample_rate=self.sample_rate)
        source_name = os.path.basename(audio_path)

        return self.ingest_pcm(
            pcm_bytes=pcm_bytes,
            language=language,
            output_opus_path=output_opus_path,
            source_name=source_name
        )

    def ingest_stream(
        self,
        chunk_generator: Iterable[bytes],
        language: Optional[str] = None,
        output_opus_path: Optional[str] = None
    ) -> Transcript:
        """
        Simulates live streaming capture by feeding sequential PCM chunks through VAD.
        Buffers speech, handles silence triggers, and generates final transcript.
        """
        total_bytes = 0

        if hasattr(self.vad, "reset"):
            self.vad.reset()

        for chunk in chunk_generator:
            if not chunk:
                continue
            if hasattr(self.vad, "process_chunk"):
                self.vad.process_chunk(chunk, sample_rate=self.sample_rate)
            self.buffer.write(chunk)
            total_bytes += len(chunk)

        if total_bytes == 0:
            return Transcript(
                id="stream_session",
                text="",
                language=language or "en",
                duration_sec=0.0,
            )

        bounded_pcm = self.buffer.read_all()
        if not bounded_pcm:
            return Transcript(
                id="stream_session",
                text="",
                language=language or "en",
                duration_sec=0.0,
            )

        duration_sec = len(bounded_pcm) / (self.sample_rate * 2)
        return self._encode_and_transcribe(
            pcm_bytes=bounded_pcm,
            duration_sec=duration_sec,
            language=language,
            output_opus_path=output_opus_path,
            source_name="stream_session",
        )
