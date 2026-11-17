# -*- coding: utf-8 -*-
"""
Speech-to-Text (STT) interfaces and local inference adapters for Plaud Replica.
Supports local whisper.cpp execution, ggml/whisper-small, and mock/offline fallback.
"""

import json
import os
import shutil
import subprocess
import tempfile
from typing import Dict, List, Optional
from datetime import datetime, timezone

from src.core.models import SpeakerSegment, Transcript


class BaseSTTEngine:
    """Abstract interface for local speech-to-text engines."""

    def transcribe(
        self,
        audio_path: str,
        language: Optional[str] = None,
        detect_speakers: bool = False
    ) -> Transcript:
        """Transcribe an audio file into a structured Transcript object."""
        raise NotImplementedError


class WhisperCppSTT(BaseSTTEngine):
    """
    Adapter for whisper.cpp command-line binary.
    Executes quantized GGML models (tiny, base, small) with minimal RAM overhead.
    """

    def __init__(
        self,
        binary_path: str = "whisper-cli",
        model_path: str = "models/ggml-small.bin",
        threads: int = 4
    ) -> None:
        self.binary_path = binary_path
        self.model_path = model_path
        self.threads = threads

    def is_available(self) -> bool:
        """Check if whisper.cpp binary and model file exist."""
        bin_found = shutil.which(self.binary_path) is not None or os.path.exists(self.binary_path)
        model_found = os.path.exists(self.model_path)
        return bool(bin_found and model_found)

    def transcribe(
        self,
        audio_path: str,
        language: Optional[str] = None,
        detect_speakers: bool = False
    ) -> Transcript:
        if not self.is_available():
            raise FileNotFoundError(
                f"whisper.cpp binary ({self.binary_path}) or model ({self.model_path}) not found."
            )

        cmd = [
            self.binary_path,
            "-m", self.model_path,
            "-f", audio_path,
            "-t", str(self.threads),
            "-oj"  # Output JSON
        ]
        if language:
            cmd.extend(["-l", language])

        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        # Parse output JSON or fallback to text
        transcript_text = result.stdout.strip()
        return Transcript(
            id=os.path.basename(audio_path),
            text=transcript_text,
            language=language or "auto",
            audio_file_path=audio_path
        )


class MockSTT(BaseSTTEngine):
    """Deterministic mock STT engine for tests and offline development."""

    def __init__(self, predefined_transcripts: Optional[Dict[str, str]] = None) -> None:
        self.predefined = predefined_transcripts or {}

    def transcribe(
        self,
        audio_path: str,
        language: Optional[str] = None,
        detect_speakers: bool = False
    ) -> Transcript:
        fname = os.path.basename(audio_path)
        text = self.predefined.get(fname, f"Transcribed speech content from {fname}.")
        return Transcript(
            id=fname,
            text=text,
            language=language or "en",
            created_at=datetime.now(timezone.utc),
            audio_file_path=audio_path
        )
