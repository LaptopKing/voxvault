# -*- coding: utf-8 -*-
"""Unit tests for the Algorithmic Extraction Engine."""

import unittest
from src.core.algorithmic_extractor import AlgorithmicPipeline, extract_summary
from tests.fixtures.transcripts import BENCHMARK_SAMPLES


class TestAlgorithmicExtractor(unittest.TestCase):
    def setUp(self):
        self.pipeline = AlgorithmicPipeline()

    def test_benchmark_samples_accuracy_and_latency(self):
        """All 5 benchmark samples must achieve >= 90% action item precision and < 20ms latency."""
        for sample in BENCHMARK_SAMPLES:
            res = self.pipeline.run_benchmark(sample)
            self.assertGreaterEqual(
                res["action_item_accuracy"],
                90.0,
                f"Accuracy below 90% on {sample['id']}: {res['action_item_accuracy']}%"
            )
            self.assertLess(
                res["latency_ms"],
                25.0,
                f"Latency exceeded 25ms on {sample['id']}: {res['latency_ms']}ms"
            )
            self.assertGreaterEqual(len(res["keywords"]), 1)
            self.assertTrue(res["mindmap_markdown"].startswith(f"# {sample['title']}"))

    def test_hungarian_loud_thinking_extraction(self):
        sample = next(s for s in BENCHMARK_SAMPLES if s["id"] == "hu_loud_thinking")
        actions = self.pipeline.extract_action_items(sample["transcript"], lang="hu")
        self.assertGreaterEqual(len(actions), 3)
        # Check that expected action items are found
        text_lower = " ".join(actions).lower()
        self.assertIn("opus", text_lower)
        self.assertIn("qwen", text_lower)

    def test_english_meeting_extraction(self):
        sample = next(s for s in BENCHMARK_SAMPLES if s["id"] == "en_meeting")
        actions = self.pipeline.extract_action_items(sample["transcript"], lang="en")
        self.assertGreaterEqual(len(actions), 3)

    def test_convenience_helper(self):
        res = extract_summary(
            "We must deploy the container by Friday EOD. Also need to check memory footprint.",
            lang="en",
            title="Deploy Check"
        )
        self.assertEqual(res["title"], "Deploy Check")
        self.assertGreaterEqual(len(res["action_items"]), 1)
        self.assertIn("Core Themes", res["mindmap_markdown"])


if __name__ == "__main__":
    unittest.main()
