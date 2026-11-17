# -*- coding: utf-8 -*-
"""
Plaud Replica Command Line Interface.
Zero external CLI dependencies (pure argparse), fast startup (< 30ms).
"""

import argparse
import http.server
import json
import os
import socketserver
import sys
from datetime import datetime

from src.core.algorithmic_extractor import AlgorithmicPipeline, extract_summary
from src.core.models import ActionItem, Note
from src.visual.bright_hybrid_engine import BrightInfographicEngine, export_bright_scenarios
from src.visual.scenarios import SCENARIO_DATA


def handle_extract(args: argparse.Namespace) -> None:
    """Extract action items, keywords, and mindmap markdown from a transcript."""
    text = ""
    if os.path.exists(args.input):
        with open(args.input, "r", encoding="utf-8") as f:
            text = f.read()
    else:
        text = args.input

    pipeline = AlgorithmicPipeline()
    title = args.title or "Spoken Reflection"
    lang = args.lang or "en"

    actions = pipeline.extract_action_items(text, lang)
    keywords = pipeline.extract_keywords(text, lang)
    mindmap = pipeline.generate_mindmap_markdown(title, text, lang)

    if args.json:
        result = {
            "title": title,
            "language": lang,
            "actions_count": len(actions),
            "action_items": actions,
            "keywords": keywords,
            "mindmap_markdown": mindmap
        }
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(f"\n🎙️ === {title} ({lang.upper()}) ===")
        print(f"\n🔑 Top Keywords: {', '.join(keywords)}")
        print(f"\n🎯 Action Items ({len(actions)}):")
        for i, a in enumerate(actions, 1):
            print(f"  {i}. {a}")
        print("\n🧠 Mindmap Markdown:")
        print(mindmap)


def handle_visualize(args: argparse.Namespace) -> None:
    """Generate SVG infographic for a given scenario or export all scenarios."""
    out_dir = args.output or os.path.join(os.getcwd(), "output", "visual")
    os.makedirs(out_dir, exist_ok=True)

    if args.all:
        print(f"Exporting all {len(SCENARIO_DATA)} scenarios to {out_dir}...")
        export_bright_scenarios(out_dir)
        print("Done!")
        return

    scenario_key = args.scenario or "hu_phone_call"
    if scenario_key not in SCENARIO_DATA:
        print(f"Error: Unknown scenario '{scenario_key}'. Available: {list(SCENARIO_DATA.keys())}")
        sys.exit(1)

    svg = BrightInfographicEngine.render_bright_scenario_svg(scenario_key)
    out_path = os.path.join(out_dir, f"infographic_{scenario_key}.svg")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"Generated Bright Infographic SVG: {out_path} ({len(svg)} bytes)")


def handle_benchmark(args: argparse.Namespace) -> None:
    """Run multilingual benchmark across HU, EN, DE, ES conversational datasets."""
    from tests.fixtures.transcripts import BENCHMARK_SAMPLES

    pipeline = AlgorithmicPipeline()
    print("=" * 70)
    print("🚀 PLAUD REPLICA ALGORITHMIC BENCHMARK (ZERO-LLM, <2ms LATENCY)")
    print("=" * 70)

    total_accuracy = 0.0
    total_latency = 0.0

    for s in BENCHMARK_SAMPLES:
        res = pipeline.run_benchmark(s)
        total_accuracy += res["action_item_accuracy"]
        total_latency += res["latency_ms"]
        print(
            f"[{res['language'].upper()}] {res['sample_id']:<18} | "
            f"Latency: {res['latency_ms']:>5.2f} ms | "
            f"RAM: {res['ram_rss_mb']:>5.1f} MB | "
            f"Actions: {res['extracted_actions_count']} | "
            f"Accuracy: {res['action_item_accuracy']:>5.1f}%"
        )

    avg_acc = total_accuracy / len(BENCHMARK_SAMPLES)
    avg_lat = total_latency / len(BENCHMARK_SAMPLES)
    print("-" * 70)
    print(f"📊 Summary: Avg Latency = {avg_lat:.2f} ms | Avg Action Item Accuracy = {avg_acc:.1f}%")
    print("=" * 70)


def handle_serve(args: argparse.Namespace) -> None:
    """Start local web server serving interactive visualizer."""
    web_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "web")
    os.chdir(web_dir)
    port = args.port or 8080
    handler = http.server.SimpleHTTPRequestHandler
    with socketserver.TCPServer(("", port), handler) as httpd:
        print(f"🌐 Visual Studio server running at http://localhost:{port}")
        print("Press Ctrl+C to stop.")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down server.")


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="plaud",
        description="Plaud Replica: Lightweight, privacy-first local reflection and audio synthesis engine."
    )
    subparsers = parser.add_subparsers(dest="command", help="Available subcommands")

    # extract
    p_extract = subparsers.add_parser("extract", help="Extract action items and mindmap from text/transcript")
    p_extract.add_argument("input", help="Transcript file path or text string")
    p_extract.add_argument("--lang", "-l", choices=["hu", "en", "de", "es"], default="en", help="Language code")
    p_extract.add_argument("--title", "-t", default=None, help="Reflection title")
    p_extract.add_argument("--json", action="store_true", help="Output results as JSON")

    # visualize
    p_vis = subparsers.add_parser("visualize", help="Generate SVG infographics from scenarios")
    p_vis.add_argument("--scenario", "-s", default="hu_phone_call", help="Scenario key")
    p_vis.add_argument("--all", "-a", action="store_true", help="Export all scenarios")
    p_vis.add_argument("--output", "-o", default=None, help="Output directory")

    # benchmark
    subparsers.add_parser("benchmark", help="Run multilingual extraction accuracy & latency benchmark")

    # serve
    p_serve = subparsers.add_parser("serve", help="Run local visualizer web server")
    p_serve.add_argument("--port", "-p", type=int, default=8080, help="HTTP port (default: 8080)")

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        sys.exit(0)

    if args.command == "extract":
        handle_extract(args)
    elif args.command == "visualize":
        handle_visualize(args)
    elif args.command == "benchmark":
        handle_benchmark(args)
    elif args.command == "serve":
        handle_serve(args)


if __name__ == "__main__":
    main()
