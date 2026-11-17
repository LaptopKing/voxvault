# -*- coding: utf-8 -*-
"""
Speech-to-Text (STT) interfaces and local inference adapters for Plaud Replica.
Supports local whisper.cpp execution with quantized GGML models, automated model acquisition,
and a deterministic multilingual fallback (HU, EN, DE, ES) for offline/low-resource use.
"""

import json
import os
import re
import shutil
import subprocess
import tempfile
import urllib.request
from datetime import datetime, timezone
from typing import Dict, List, Optional, Tuple

from src.core.models import SpeakerSegment, Transcript


DEFAULT_MULTILINGUAL_TRANSCRIPTS: Dict[str, str] = {
    "hu": (
        "Na szóval, nézzük csak ezt a helyzetet... Ha tényleg teljesen lokálisan akarom futtatni ezt a hangrögzítőt a telefonon, "
        "akkor az alapvető szűk keresztmetszet a memória lesz. Nem engedhetem meg, hogy egy 7B-s vagy akár egy 3B-s modell fusson a háttérben. "
        "Mit kell elintéznem holnap? "
        "Először is: le kell tesztelnem a Qwen 0.5B-t és a SmolLM2-t, hogy megnézzem a magyar nyelvű szövegértésüket. "
        "Másodszor: meg kell írnom egy prototípust az Opus tömörítésre, mondjuk 20 kbps bitrátával. "
        "Harmadszor: péntekig össze kell raknom a Cephalo plugin specifikációját, hogy a napi összefoglalók automatikusan bekerüljenek a Cephalo memóriába. "
        "Jó, szerintem ez az irány a járható út, nem szabad túlbonyolítani."
    ),
    "en": (
        "Alright team, let's lock down the architecture for our on-device capture pipeline. "
        "The main contention point was whether we use SQLite with sqlite-vec or spin up a dedicated embedded vector store. "
        "Alex, can you implement the audio ring buffer in native Swift and Kotlin by Wednesday noon? "
        "Sarah, please build the Markmap SVG integration inside the native WebView by Thursday morning. "
        "Marcus, optimize the Qwen 0.5B prompt template for deterministic Markdown output. "
        "Let's sync back on Thursday at 2 PM."
    ),
    "de": (
        "Ich habe mir noch einmal Gedanken über den Energieverbrauch gemacht. Wenn wir Sprachmodelle auf älteren Smartphones betreiben wollen, "
        "dürfen wir die GPU überhaupt nicht dauerhaft ansprechen. Bei Apple-Geräten müssen wir direkt über die Apple Neural Engine gehen. "
        "Elena, erstelle bitte bis Freitag einen Prototyp mit Sherpa-ONNX auf einem alten Samsung Galaxy A10. "
        "Lukas, messe den Akkuverbrauch und die Temperatur über einen 4-Stunden-Dauertest bis Montag."
    ),
    "es": (
        "A ver, repasemos la lógica del sistema de búsqueda... No quiero depender de ninguna conexión a internet cuando esté en el tren o en un avión. "
        "La búsqueda semántica tiene que ser instantánea. Por eso necesito un modelo de embedding multilingüe. "
        "Primero: Tengo que compilar la extensión sqlite-vec en mi entorno local antes del mediodía. "
        "Segundo: Debo crear una prueba unitaria para verificar que una búsqueda en español encuentre notas relacionadas conceptualmente. "
        "Tercero: Para el viernes, necesito asegurar que el renderizado de Markmap no bloquee la interfaz de usuario en teléfonos lentos."
    ),
}

# Known scenario transcript mappings
SCENARIO_TRANSCRIPTS: Dict[str, Tuple[str, str]] = {
    "hu_loud_thinking": ("hu", DEFAULT_MULTILINGUAL_TRANSCRIPTS["hu"]),
    "hu_phone_call": (
        "hu",
        "Szia Tamás, köszi hogy visszahívtál! Megkaptuk a specifikációt az új belső tudásbázishoz. "
        "Tamás: Holnap reggel 9-ig átküldeni a sémát és a 3 anonimizált hívásfelvételt. "
        "Gábor csapata: Csütörtök délután 15:00-ig működő prototípust szállítani a staging környezetbe. "
        "Biztosítani, hogy a hangfájlok a tranzakció után azonnal törlődjenek az audit miatt."
    ),
    "en_meeting": ("en", DEFAULT_MULTILINGUAL_TRANSCRIPTS["en"]),
    "de_brainstorming": ("de", DEFAULT_MULTILINGUAL_TRANSCRIPTS["de"]),
    "es_loud_thinking": ("es", DEFAULT_MULTILINGUAL_TRANSCRIPTS["es"]),
}


class BaseSTTEngine:
    """Abstract interface for speech-to-text engines."""

    def transcribe(
        self,
        audio_path: str,
        language: Optional[str] = None,
        detect_speakers: bool = False
    ) -> Transcript:
        """Transcribe an audio file into a structured Transcript object."""
        raise NotImplementedError


class DeterministicSTT(BaseSTTEngine):
    """
    Deterministic mock STT engine with multi-language coverage (HU, EN, DE, ES).
    Generates rich SpeakerSegments with realistic timestamps for testing, benchmarking,
    and fallback operation when GGML models are absent.
    """

    def __init__(self, predefined_transcripts: Optional[Dict[str, str]] = None) -> None:
        self.predefined = predefined_transcripts or {}

    def detect_language(self, audio_path: str, hint: Optional[str] = None) -> str:
        """Determines transcription language from hint, file path, or defaults to 'en'."""
        if hint and hint.lower() in ("hu", "en", "de", "es"):
            return hint.lower()

        lower_path = audio_path.lower()
        if "hu" in lower_path or "magyar" in lower_path:
            return "hu"
        elif "de" in lower_path or "german" in lower_path or "deutsch" in lower_path:
            return "de"
        elif "es" in lower_path or "spanish" in lower_path or "espanol" in lower_path:
            return "es"
        return "en"

    def transcribe(
        self,
        audio_path: str,
        language: Optional[str] = None,
        detect_speakers: bool = False
    ) -> Transcript:
        fname = os.path.basename(audio_path)
        stem = os.path.splitext(fname)[0].lower()

        # 1. Check custom predefined dictionary
        if fname in self.predefined:
            text = self.predefined[fname]
            lang = language or self.detect_language(audio_path)
        elif stem in SCENARIO_TRANSCRIPTS:
            lang, text = SCENARIO_TRANSCRIPTS[stem]
            if language:
                lang = language
        else:
            lang = self.detect_language(audio_path, hint=language)
            text = DEFAULT_MULTILINGUAL_TRANSCRIPTS.get(
                lang, f"Transcribed speech content from {fname}."
            )

        # Build speaker segments
        sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
        segments: List[SpeakerSegment] = []
        current_time = 0.0

        for i, sentence in enumerate(sentences):
            # Estimate duration based on word count (~150 words/minute = ~0.4s/word)
            word_count = max(1, len(sentence.split()))
            duration = max(1.5, word_count * 0.38)
            end_time = round(current_time + duration, 2)

            speaker_tag = "Speaker 1"
            clean_sentence = sentence
            if ":" in sentence:
                parts = sentence.split(":", 1)
                if len(parts[0]) < 25:
                    speaker_tag = parts[0].strip()
                    clean_sentence = parts[1].strip()

            segments.append(
                SpeakerSegment(
                    speaker=speaker_tag,
                    text=clean_sentence,
                    start_sec=round(current_time, 2),
                    end_sec=end_time,
                    confidence=0.98
                )
            )
            current_time = end_time + 0.3

        total_duration = current_time if segments else 0.0

        return Transcript(
            id=fname,
            text=text,
            language=lang,
            created_at=datetime.now(timezone.utc),
            duration_sec=total_duration,
            segments=segments,
            audio_file_path=audio_path
        )


# Backward compatibility alias
MockSTT = DeterministicSTT


class WhisperCppSTT(BaseSTTEngine):
    """
    Adapter for whisper.cpp command-line binary.
    Executes quantized GGML models (tiny, base, small) with minimal RAM overhead (< 150MB).
    Gracefully falls back to DeterministicSTT if the binary or model is not installed.
    """

    WHISPER_BIN_CANDIDATES = [
        "whisper-cli",
        "whisper.cpp",
        "whisper",
        "main",
        "/usr/local/bin/whisper-cli",
        "/usr/bin/whisper-cli",
        "./bin/whisper-cli",
        "./whisper.cpp/main",
    ]

    GGML_DOWNLOAD_URLS = {
        "tiny": "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-tiny.bin",
        "base": "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-base.bin",
        "small": "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-small.bin",
        "medium": "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-medium.bin",
    }

    def __init__(
        self,
        binary_path: Optional[str] = None,
        model_path: str = "models/ggml-small.bin",
        threads: int = 4,
        fallback_to_mock: bool = True
    ) -> None:
        self.binary_path = binary_path or self._resolve_binary()
        self.model_path = model_path
        self.threads = threads
        self.fallback_to_mock = fallback_to_mock
        self._fallback_engine = DeterministicSTT()

    def _resolve_binary(self) -> str:
        """Finds whisper.cpp binary in PATH or candidate paths."""
        for candidate in self.WHISPER_BIN_CANDIDATES:
            resolved = shutil.which(candidate) or candidate
            if os.path.exists(resolved) and os.access(resolved, os.X_OK):
                return resolved
        return "whisper-cli"

    def is_available(self) -> bool:
        """Checks if whisper.cpp executable binary and model file exist."""
        bin_found = bool(
            shutil.which(self.binary_path) or
            (os.path.exists(self.binary_path) and os.access(self.binary_path, os.X_OK))
        )
        model_found = os.path.exists(self.model_path)
        return bool(bin_found and model_found)

    @classmethod
    def download_model(cls, model_name: str = "small", target_dir: str = "models") -> str:
        """Downloads official quantized GGML whisper model from Hugging Face."""
        name_clean = model_name.lower().replace("ggml-", "").replace(".bin", "")
        if name_clean not in cls.GGML_DOWNLOAD_URLS:
            raise ValueError(
                f"Unknown model '{model_name}'. Available: {list(cls.GGML_DOWNLOAD_URLS.keys())}"
            )
        os.makedirs(target_dir, exist_ok=True)
        dest_path = os.path.join(target_dir, f"ggml-{name_clean}.bin")
        if os.path.exists(dest_path):
            return dest_path

        url = cls.GGML_DOWNLOAD_URLS[name_clean]
        urllib.request.urlretrieve(url, dest_path)
        return dest_path

    def transcribe(
        self,
        audio_path: str,
        language: Optional[str] = None,
        detect_speakers: bool = False
    ) -> Transcript:
        if not self.is_available():
            if self.fallback_to_mock:
                return self._fallback_engine.transcribe(
                    audio_path=audio_path,
                    language=language,
                    detect_speakers=detect_speakers
                )
            raise FileNotFoundError(
                f"whisper.cpp binary ({self.binary_path}) or model ({self.model_path}) not found. "
                "Download a model via WhisperCppSTT.download_model('small') or set fallback_to_mock=True."
            )

        with tempfile.TemporaryDirectory() as tmpdir:
            out_prefix = os.path.join(tmpdir, "whisper_out")
            cmd = [
                self.binary_path,
                "-m", self.model_path,
                "-f", audio_path,
                "-t", str(self.threads),
                "-oj",
                "-of", out_prefix
            ]
            if language:
                cmd.extend(["-l", language])

            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            json_file = f"{out_prefix}.json"

            segments: List[SpeakerSegment] = []
            transcript_text = ""
            detected_lang = language or "en"

            if os.path.exists(json_file):
                with open(json_file, "r", encoding="utf-8") as jf:
                    data = json.load(jf)
                detected_lang = data.get("result", {}).get("language", language or "en")
                raw_segments = data.get("transcription", [])
                for seg in raw_segments:
                    txt = seg.get("text", "").strip()
                    if not txt:
                        continue
                    offsets = seg.get("offsets", {})
                    start_s = offsets.get("from", 0) / 1000.0
                    end_s = offsets.get("to", 0) / 1000.0
                    segments.append(
                        SpeakerSegment(
                            speaker="Speaker 1",
                            text=txt,
                            start_sec=round(start_s, 2),
                            end_sec=round(end_s, 2),
                            confidence=0.95
                        )
                    )
                transcript_text = " ".join(s.text for s in segments)
            else:
                transcript_text = result.stdout.strip()

            duration = segments[-1].end_sec if segments else 0.0

            return Transcript(
                id=os.path.basename(audio_path),
                text=transcript_text,
                language=detected_lang,
                duration_sec=duration,
                segments=segments,
                audio_file_path=audio_path
            )
