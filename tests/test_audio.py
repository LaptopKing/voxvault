# -*- coding: utf-8 -*-
"""
Comprehensive tests for Audio capture, VAD, Ring Buffer, Opus chunking, STT, and Ingestion Pipeline.
Uses pure standard library (wave, struct, math, tempfile) with zero external test dependencies.
"""

import io
import json
import math
import os
import struct
import subprocess
import tempfile
import unittest
import wave

from src.audio.buffer import AudioRingBuffer, OpusChunker
from src.audio.pipeline import AudioIngestionPipeline
from src.audio.stt import DeterministicSTT, MockSTT, WhisperCppSTT
from src.audio.vad import (
    EnergyVAD,
    VADState,
    IDLE,
    SPEECH_ACTIVE,
    SILENCE_RUNNING,
    SPEECH_SEGMENT_COMPLETE,
)
from src.core.models import Transcript


def generate_synthetic_pcm(
    duration_sec: float,
    sample_rate: int = 16000,
    frequency: float = 440.0,
    amplitude: float = 12000.0,
    is_silence: bool = False
) -> bytes:
    """Generates raw 16-bit signed little-endian mono PCM samples."""
    num_samples = int(duration_sec * sample_rate)
    if is_silence:
        return b"\x00" * (num_samples * 2)

    frames = bytearray()
    for i in range(num_samples):
        t = i / sample_rate
        sample_val = int(amplitude * math.sin(2.0 * math.pi * frequency * t))
        # Clamp to 16-bit signed range
        sample_val = max(-32768, min(32767, sample_val))
        frames.extend(struct.pack("<h", sample_val))
    return bytes(frames)


def write_synthetic_wav(
    file_path: str,
    duration_sec: float,
    sample_rate: int = 16000,
    frequency: float = 440.0,
    amplitude: float = 12000.0,
    is_silence: bool = False
) -> str:
    """Writes a standard RIFF/WAV file containing synthetic PCM audio."""
    pcm = generate_synthetic_pcm(
        duration_sec=duration_sec,
        sample_rate=sample_rate,
        frequency=frequency,
        amplitude=amplitude,
        is_silence=is_silence
    )
    with wave.open(file_path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)  # 16-bit
        wf.setframerate(sample_rate)
        wf.writeframes(pcm)
    return file_path


class TestVoiceActivityDetection(unittest.TestCase):
    """Tests for pure Python energy (RMS) + ZCR VAD and streaming state machine."""

    def setUp(self):
        self.sample_rate = 16000
        self.vad = EnergyVAD(
            energy_threshold=300.0,
            zcr_threshold=0.03,
            silence_threshold_sec=5.0,
            sample_rate=self.sample_rate
        )

    def test_rms_energy_calculation(self):
        """Flat silence yields 0.0 RMS energy, tone yields high RMS energy."""
        silence_chunk = generate_synthetic_pcm(0.1, is_silence=True)
        tone_chunk = generate_synthetic_pcm(0.1, frequency=440.0, amplitude=10000.0)

        silence_rms = self.vad.calculate_energy(silence_chunk)
        tone_rms = self.vad.calculate_energy(tone_chunk)

        self.assertEqual(silence_rms, 0.0)
        # Sine wave RMS = amplitude / sqrt(2) ~= 10000 / 1.414 = 7071
        self.assertAlmostEqual(tone_rms, 7071.0, delta=200.0)

    def test_zcr_calculation(self):
        """Silence has 0.0 ZCR; 440Hz sine wave has predictable crossings."""
        silence_chunk = generate_synthetic_pcm(0.1, is_silence=True)
        tone_chunk = generate_synthetic_pcm(0.1, frequency=440.0, amplitude=10000.0)

        silence_zcr = self.vad.calculate_zcr(silence_chunk)
        tone_zcr = self.vad.calculate_zcr(tone_chunk)

        self.assertEqual(silence_zcr, 0.0)
        # 440 Hz -> 880 crossings/sec -> 880 / 16000 = 0.055 ZCR
        self.assertAlmostEqual(tone_zcr, 0.055, delta=0.01)

    def test_is_speech_detection(self):
        """Speech detector identifies active tone as speech and silence as non-speech."""
        silence_chunk = generate_synthetic_pcm(0.05, is_silence=True)
        tone_chunk = generate_synthetic_pcm(0.05, frequency=440.0, amplitude=5000.0)

        self.assertFalse(self.vad.is_speech(silence_chunk, sample_rate=self.sample_rate))
        self.assertTrue(self.vad.is_speech(tone_chunk, sample_rate=self.sample_rate))

    def test_streaming_state_transitions(self):
        """Validates streaming state machine transitions across speech, silence, and timeout."""
        vad = EnergyVAD(silence_threshold_sec=2.0, sample_rate=16000)
        self.assertEqual(vad.state, VADState.IDLE)

        tone_100ms = generate_synthetic_pcm(0.1, frequency=440.0, amplitude=8000.0)
        silence_100ms = generate_synthetic_pcm(0.1, is_silence=True)

        # 1. Feed silence while idle -> remains IDLE
        state = vad.process_chunk(silence_100ms)
        self.assertEqual(state, VADState.IDLE)

        # 2. Feed speech -> transitions to SPEECH_ACTIVE
        state = vad.process_chunk(tone_100ms)
        self.assertEqual(state, VADState.SPEECH_ACTIVE)

        # 3. Feed more speech -> remains SPEECH_ACTIVE
        state = vad.process_chunk(tone_100ms)
        self.assertEqual(state, VADState.SPEECH_ACTIVE)

        # 4. Feed silence -> transitions to SILENCE_RUNNING
        state = vad.process_chunk(silence_100ms)
        self.assertEqual(state, VADState.SILENCE_RUNNING)

        # 5. Voice resumes before timeout -> transitions back to SPEECH_ACTIVE
        state = vad.process_chunk(tone_100ms)
        self.assertEqual(state, VADState.SPEECH_ACTIVE)

        # 6. Feed silence up to and past silence_threshold_sec (2.0s = 20 chunks of 100ms)
        for i in range(19):
            state = vad.process_chunk(silence_100ms)
            self.assertEqual(state, VADState.SILENCE_RUNNING)

        # The 20th chunk hits 2.0s total silence -> SPEECH_SEGMENT_COMPLETE!
        state = vad.process_chunk(silence_100ms)
        self.assertEqual(state, VADState.SPEECH_SEGMENT_COMPLETE)

        # 7. Pop completed segment
        segment_bytes = vad.pop_completed_segment()
        self.assertIsNotNone(segment_bytes)
        self.assertGreater(len(segment_bytes), 0)
        self.assertEqual(vad.state, VADState.IDLE)

    def test_detect_speech_segments_split(self):
        """detect_speech_segments splits alternating tone-silence-tone stream."""
        # 1.0s tone + 6.0s silence + 1.0s tone
        tone = generate_synthetic_pcm(1.0, frequency=440.0, amplitude=8000.0)
        silence = generate_synthetic_pcm(6.0, is_silence=True)
        stream = tone + silence + tone

        vad = EnergyVAD(silence_threshold_sec=5.0, sample_rate=16000)
        segments = vad.detect_speech_segments(stream, sample_rate=16000, silence_threshold_sec=5.0)

        # Should find two distinct segments because silence (6.0s) > threshold (5.0s)
        self.assertEqual(len(segments), 2)
        # Segment 1 starts near 0.0 and ends around 1.0
        self.assertAlmostEqual(segments[0][0], 0.0, delta=0.1)
        self.assertAlmostEqual(segments[0][1], 1.0, delta=0.2)
        # Segment 2 starts around 7.0 and ends around 8.0
        self.assertAlmostEqual(segments[1][0], 7.0, delta=0.2)
        self.assertAlmostEqual(segments[1][1], 8.0, delta=0.2)


class TestAudioRingBufferAndPrivacy(unittest.TestCase):
    """Tests for thread-safe circular memory ring buffer and secure purge_raw()."""

    def test_circular_buffer_capacity(self):
        """Buffer writes data, calculates duration, and bounds memory on overflow."""
        # 16kHz, 16-bit mono = 32000 bytes/sec
        buf = AudioRingBuffer(max_seconds=1.0, sample_rate=16000, bytes_per_sample=2)
        self.assertEqual(buf.max_bytes, 32000)

        chunk_half_sec = b"\x01" * 16000
        buf.write(chunk_half_sec)
        self.assertAlmostEqual(buf.duration_seconds, 0.5, places=2)

        # Write another half second -> full 1.0s
        buf.write(chunk_half_sec)
        self.assertAlmostEqual(buf.duration_seconds, 1.0, places=2)
        self.assertEqual(len(buf.read_all()), 32000)

        # Write 1 more second with distinct byte marker b"\x02" -> overflows and drops oldest
        buf.write(b"\x02" * 32000)
        self.assertAlmostEqual(buf.duration_seconds, 1.0, places=2)
        data = buf.read_all()
        self.assertEqual(len(data), 32000)
        # Oldest b"\x01" bytes were evicted; only b"\x02" remain
        self.assertEqual(data, b"\x02" * 32000)

    def test_drain(self):
        """Drain returns all data and clears the buffer."""
        buf = AudioRingBuffer(max_seconds=2.0)
        buf.write(b"ABCDEF123456")
        drained = buf.drain()
        self.assertEqual(drained, b"ABCDEF123456")
        self.assertEqual(len(buf.read_all()), 0)
        self.assertEqual(buf.duration_seconds, 0.0)

    def test_purge_raw_memory(self):
        """purge_raw() overwrites memory with zeroes before clearing for privacy."""
        buf = AudioRingBuffer(max_seconds=2.0)
        buf.write(b"\xFF" * 1024)
        self.assertEqual(len(buf.buffer), 1024)

        buf.purge_raw()
        self.assertEqual(len(buf.buffer), 0)
        self.assertEqual(buf.total_bytes_written, 0)
        self.assertEqual(buf.duration_seconds, 0.0)

    def test_purge_file_disk(self):
        """purge_file() overwrites disk file with zeroes and deletes it."""
        with tempfile.NamedTemporaryFile(delete=False) as tf:
            tf.write(b"confidential audio recording data")
            path = tf.name

        self.assertTrue(os.path.exists(path))
        AudioRingBuffer.purge_file(path)
        self.assertFalse(os.path.exists(path))


class TestOpusCompression(unittest.TestCase):
    """Tests for /usr/sbin/ffmpeg subprocess Opus encoding, decoding, and chunking."""

    def setUp(self):
        self.chunker = OpusChunker(target_bitrate_kbps=20, chunk_duration_sec=1.0)
        self.sample_rate = 16000

    def test_estimate_file_size(self):
        """20 kbps Opus bitrate produces ~2.5 KB/s."""
        # 10 seconds at 20kbps = 25,000 bytes
        est = self.chunker.estimate_file_size_bytes(10.0)
        self.assertEqual(est, 25000)

    def test_chunk_stream(self):
        """chunk_stream yields correct slice sizes."""
        # 2 seconds = 64000 bytes -> two 1-second chunks
        raw = b"\x00" * 64000
        chunks = list(self.chunker.chunk_stream(raw, sample_rate=16000, bytes_per_sample=2))
        self.assertEqual(len(chunks), 2)
        self.assertEqual(len(chunks[0]), 32000)
        self.assertEqual(len(chunks[1]), 32000)

    def test_encode_pcm_to_opus_pipe(self):
        """Encodes raw PCM tone to Opus format in memory via pipe."""
        pcm = generate_synthetic_pcm(1.0, sample_rate=16000, frequency=440.0)
        opus_bytes = self.chunker.encode_pcm_to_opus(pcm, sample_rate=16000, channels=1)

        self.assertGreater(len(opus_bytes), 0)
        # Valid Opus/Ogg stream begins with OggS magic header
        self.assertTrue(opus_bytes.startswith(b"OggS"))
        # 1 second PCM (32,000 bytes) compressed to < 4,000 bytes (typical Opus is ~2.5KB)
        self.assertLess(len(opus_bytes), 4500)

    def test_encode_pcm_to_opus_file(self):
        """Encodes raw PCM tone directly to .opus file."""
        pcm = generate_synthetic_pcm(1.0, sample_rate=16000, frequency=440.0)
        with tempfile.NamedTemporaryFile(suffix=".opus", delete=False) as tf:
            out_path = tf.name

        try:
            res_bytes = self.chunker.encode_pcm_to_opus(
                pcm, sample_rate=16000, channels=1, output_file=out_path
            )
            self.assertTrue(os.path.exists(out_path))
            file_size = os.path.getsize(out_path)
            self.assertEqual(len(res_bytes), file_size)
            self.assertGreater(file_size, 0)
        finally:
            if os.path.exists(out_path):
                os.unlink(out_path)

    def test_decode_to_pcm(self):
        """Decodes Opus byte stream back into 16kHz s16le PCM."""
        pcm_in = generate_synthetic_pcm(1.0, sample_rate=16000, frequency=440.0)
        opus_bytes = self.chunker.encode_pcm_to_opus(pcm_in, sample_rate=16000)

        decoded_pcm = self.chunker.decode_to_pcm(opus_bytes, sample_rate=16000)
        # Decoded PCM duration should match 1.0 second (32000 bytes +/- small codec padding)
        self.assertAlmostEqual(len(decoded_pcm), 32000, delta=2000)


class TestSpeechToTextEngines(unittest.TestCase):
    """Tests for DeterministicSTT and WhisperCppSTT adapters."""

    def test_deterministic_stt_multilingual(self):
        """DeterministicSTT produces appropriate transcripts and segments for HU, EN, DE, ES."""
        stt = DeterministicSTT()

        # Hungarian
        tr_hu = stt.transcribe("sample_note.wav", language="hu")
        self.assertEqual(tr_hu.language, "hu")
        self.assertIn("lokálisan", tr_hu.text)
        self.assertGreater(len(tr_hu.segments), 0)

        # English
        tr_en = stt.transcribe("sample_note.wav", language="en")
        self.assertEqual(tr_en.language, "en")
        self.assertIn("architecture", tr_en.text)

        # German
        tr_de = stt.transcribe("sample_note.wav", language="de")
        self.assertEqual(tr_de.language, "de")
        self.assertIn("Energieverbrauch", tr_de.text)

        # Spanish
        tr_es = stt.transcribe("sample_note.wav", language="es")
        self.assertEqual(tr_es.language, "es")
        self.assertIn("búsqueda", tr_es.text)

    def test_deterministic_stt_language_detection_from_path(self):
        """Detects language automatically when file path contains language indicators."""
        stt = DeterministicSTT()
        tr = stt.transcribe("/path/to/recordings/hu_phone_call.wav")
        self.assertEqual(tr.language, "hu")
        self.assertIn("Tamás", tr.text)

    def test_whisper_cpp_stt_fallback(self):
        """WhisperCppSTT falls back cleanly to deterministic transcript when binary is absent."""
        whisper = WhisperCppSTT(
            binary_path="/nonexistent/path/whisper-cli",
            model_path="/nonexistent/model.bin",
            fallback_to_mock=True
        )
        self.assertFalse(whisper.is_available())
        tr = whisper.transcribe("meeting_recording.wav", language="en")
        self.assertEqual(tr.language, "en")
        self.assertIn("architecture", tr.text)

    def test_whisper_cpp_stt_strict_error_when_no_fallback(self):
        """WhisperCppSTT raises FileNotFoundError when fallback_to_mock is False."""
        whisper = WhisperCppSTT(
            binary_path="/nonexistent/path/whisper-cli",
            model_path="/nonexistent/model.bin",
            fallback_to_mock=False
        )
        with self.assertRaises(FileNotFoundError):
            whisper.transcribe("meeting.wav")


class TestAudioIngestionPipeline(unittest.TestCase):
    """End-to-end tests for AudioIngestionPipeline."""

    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.tmpdir.cleanup()

    def test_pipeline_file_ingestion(self):
        """Pipeline ingests WAV file, compresses to Opus, transcribes, and purges RAM."""
        wav_path = os.path.join(self.tmpdir.name, "hu_reflection.wav")
        opus_path = os.path.join(self.tmpdir.name, "hu_reflection.opus")

        # Create 1.5s synthetic tone WAV
        write_synthetic_wav(wav_path, duration_sec=1.5, frequency=440.0)

        pipeline = AudioIngestionPipeline(silence_threshold_sec=3.0, auto_purge_raw=True)
        transcript = pipeline.ingest_file(
            audio_path=wav_path,
            language="hu",
            output_opus_path=opus_path
        )

        self.assertIsInstance(transcript, Transcript)
        self.assertEqual(transcript.language, "hu")
        self.assertAlmostEqual(transcript.duration_sec, 1.5, delta=0.2)
        self.assertTrue(os.path.exists(opus_path))
        self.assertGreater(os.path.getsize(opus_path), 0)

        # Verify privacy purge cleared buffer
        self.assertEqual(len(pipeline.buffer.read_all()), 0)

    def test_pipeline_streaming_simulation(self):
        """Pipeline ingests stream of PCM chunks, tracking VAD and producing transcript."""
        pipeline = AudioIngestionPipeline(silence_threshold_sec=2.0)

        def chunk_stream():
            # 5 chunks of 200ms tone
            for _ in range(5):
                yield generate_synthetic_pcm(0.2, frequency=440.0)
            # 3 chunks of 200ms silence
            for _ in range(3):
                yield generate_synthetic_pcm(0.2, is_silence=True)

        transcript = pipeline.ingest_stream(chunk_stream(), language="en")
        self.assertIsInstance(transcript, Transcript)
        self.assertEqual(transcript.language, "en")
        # Total duration = 5 * 0.2 + 3 * 0.2 = 1.6s
        self.assertAlmostEqual(transcript.duration_sec, 1.6, delta=0.2)
        # Buffer was purged
        self.assertEqual(len(pipeline.buffer.read_all()), 0)

    def test_cli_ingest_audio_command(self):
        """CLI ingest-audio executes and outputs valid JSON transcript with extraction."""
        wav_path = os.path.join(self.tmpdir.name, "cli_test_en.wav")
        write_synthetic_wav(wav_path, duration_sec=1.0, frequency=440.0)

        cmd = [
            "python3",
            "-m",
            "src.cli.main",
            "ingest-audio",
            wav_path,
            "--lang", "en",
            "--json",
            "--extract"
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, check=True)
        data = json.loads(proc.stdout)

        self.assertEqual(data["language"], "en")
        self.assertIn("extraction", data)
        self.assertIn("action_items", data["extraction"])
        self.assertIn("mindmap_markdown", data["extraction"])


if __name__ == "__main__":
    unittest.main()
