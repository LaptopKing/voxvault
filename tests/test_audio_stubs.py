# -*- coding: utf-8 -*-
"""Unit tests for Audio Ring Buffer, VAD and STT Interfaces."""

import unittest
from src.audio import AudioRingBuffer, EnergyVAD, OpusChunker, MockSTT


class TestAudioSubsystem(unittest.TestCase):
    def test_audio_ring_buffer(self):
        """Buffer writes data, calculates duration, and bounds memory."""
        # 16000 Hz, 2 bytes/sample -> 32000 bytes/sec
        buf = AudioRingBuffer(max_seconds=2.0, sample_rate=16000, bytes_per_sample=2)
        one_sec = b"\x00" * 32000
        buf.write(one_sec)
        self.assertAlmostEqual(buf.duration_seconds, 1.0, places=2)

        # Write 2 more seconds -> should cap at 2.0 seconds (64000 bytes)
        buf.write(one_sec * 2)
        self.assertAlmostEqual(buf.duration_seconds, 2.0, places=2)
        self.assertEqual(len(buf.read_all()), 64000)

        # Drain
        drained = buf.drain()
        self.assertEqual(len(drained), 64000)
        self.assertEqual(buf.duration_seconds, 0.0)

    def test_energy_vad_silence(self):
        """EnergyVAD correctly identifies flat zero silence as non-speech."""
        vad = EnergyVAD(energy_threshold=200.0)
        silence = b"\x00" * 960  # 30ms of 16kHz 16-bit PCM
        self.assertFalse(vad.is_speech(silence, sample_rate=16000))

    def test_opus_chunker(self):
        """OpusChunker estimates sizes and slices stream chunks."""
        chunker = OpusChunker(target_bitrate_kbps=20, chunk_duration_sec=1.0)
        est = chunker.estimate_file_size_bytes(duration_sec=60.0)
        # 20kbps = 2500 bytes/sec * 60 = 150,000 bytes
        self.assertEqual(est, 150000)

        # 3 seconds of audio (96000 bytes) chunked into 1.0s slices (32000 bytes)
        raw_stream = b"\x01" * 96000
        chunks = list(chunker.chunk_stream(raw_stream, sample_rate=16000, bytes_per_sample=2))
        self.assertEqual(len(chunks), 3)
        self.assertEqual(len(chunks[0]), 32000)

    def test_mock_stt(self):
        """MockSTT returns expected transcript."""
        stt = MockSTT({"voice_note.wav": "Testing voice note transcription."})
        tr = stt.transcribe("path/to/voice_note.wav", language="en")
        self.assertEqual(tr.text, "Testing voice note transcription.")
        self.assertEqual(tr.language, "en")


if __name__ == "__main__":
    unittest.main()
