# -*- coding: utf-8 -*-
"""
VoxVault Command Line Interface.
Zero external CLI dependencies (pure argparse), fast startup (< 30ms).
"""

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime


def handle_extract(args: argparse.Namespace) -> None:
    """Extract action items, keywords, and mindmap markdown from a transcript."""
    from src.core.algorithmic_extractor import AlgorithmicPipeline

    text = ""
    if os.path.isdir(args.input):
        print(f"Error: Expected a transcript file or text string, got directory '{args.input}'", file=sys.stderr)
        sys.exit(1)
    if os.path.isfile(args.input):
        try:
            with open(args.input, "r", encoding="utf-8") as f:
                text = f.read()
        except (UnicodeDecodeError, OSError) as exc:
            print(f"Error: Failed to read transcript file '{args.input}': {exc}", file=sys.stderr)
            sys.exit(1)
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
    from src.visual.scenarios import SCENARIO_DATA
    from src.visual.templates import TemplateEngine, TemplateFactory

    out_dir = args.output or os.path.join(os.getcwd(), "output", "visual")
    os.makedirs(out_dir, exist_ok=True)
    template_choice = getattr(args, "template", "auto")

    if args.all:
        print(f"Exporting all {len(SCENARIO_DATA)} scenarios to {out_dir} with template '{template_choice}'...")
        for key, s_data in SCENARIO_DATA.items():
            svg = TemplateEngine.render(template_choice, s_data)
            t_name = template_choice if template_choice != "auto" else TemplateFactory.detect_template(s_data)
            svg_path = os.path.join(out_dir, f"infographic_{key}_{t_name}.svg")
            TemplateEngine.export_svg(svg, svg_path)
            print(f"  ✓ SVG: {svg_path}")
            if getattr(args, "png", False):
                png_path = os.path.join(out_dir, f"infographic_{key}_{t_name}.png")
                res = TemplateEngine.export_png(svg, png_path)
                if res:
                    print(f"    ✓ PNG: {png_path}")
        print("Done!")
        return

    scenario_key = args.scenario or "hu_phone_call"
    if scenario_key not in SCENARIO_DATA:
        print(f"Error: Unknown scenario '{scenario_key}'. Available: {list(SCENARIO_DATA.keys())}")
        sys.exit(1)

    data = SCENARIO_DATA[scenario_key]
    svg = TemplateEngine.render(template_choice, data)
    t_name = template_choice if template_choice != "auto" else TemplateFactory.detect_template(data)
    out_path = os.path.join(out_dir, f"infographic_{scenario_key}.svg")
    TemplateEngine.export_svg(svg, out_path)
    print(f"Generated Bright Infographic SVG ({t_name}): {out_path} ({len(svg)} bytes)")

    if getattr(args, "png", False):
        png_path = os.path.join(out_dir, f"infographic_{scenario_key}.png")
        res = TemplateEngine.export_png(svg, png_path)
        if res:
            print(f"Generated Headless PNG ({t_name}): {png_path}")


def handle_benchmark(args: argparse.Namespace) -> None:
    """Run multilingual benchmark across HU, EN, DE, ES conversational datasets."""
    from src.core.algorithmic_extractor import AlgorithmicPipeline
    from tests.fixtures.transcripts import BENCHMARK_SAMPLES

    pipeline = AlgorithmicPipeline()
    print("=" * 70)
    print("🚀 VOXVAULT ALGORITHMIC BENCHMARK (ZERO-LLM, <2ms LATENCY)")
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
    import http.server
    import socketserver

    web_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "web")
    if not os.path.isdir(web_dir):
        print(f"Error: Web studio directory not found at '{web_dir}'", file=sys.stderr)
        sys.exit(1)
    port = 8080 if args.port is None else args.port
    if port < 1 or port > 65535:
        print(f"Error: Invalid port {port}. Must be between 1 and 65535.", file=sys.stderr)
        sys.exit(1)
    os.chdir(web_dir)
    handler = http.server.SimpleHTTPRequestHandler
    try:
        with socketserver.TCPServer(("127.0.0.1", port), handler) as httpd:
            print(f"🌐 Visual Studio server running at http://127.0.0.1:{port}")
            print("Press Ctrl+C to stop.")
            try:
                httpd.serve_forever()
            except KeyboardInterrupt:
                print("\nShutting down server.")
    except OSError as exc:
        print(f"Error: Failed to start server on 127.0.0.1:{port}: {exc}", file=sys.stderr)
        sys.exit(1)


def handle_ingest_audio(args: argparse.Namespace) -> None:
    """Ingest an audio file through VAD, Opus buffer, and STT."""
    from src.audio.pipeline import AudioIngestionPipeline

    if not os.path.isfile(args.input):
        print(f"Error: Audio file not found at '{args.input}'", file=sys.stderr)
        sys.exit(1)

    if not args.json:
        print(f"🎙️ Ingesting audio: {args.input}")
    pipeline = AudioIngestionPipeline(silence_threshold_sec=args.silence_sec)
    try:
        transcript = pipeline.ingest_file(
            audio_path=args.input,
            language=args.lang,
            output_opus_path=args.output_opus
        )
    except (subprocess.CalledProcessError, OSError, ValueError) as exc:
        print(f"Error: Failed to ingest audio '{args.input}': {exc}", file=sys.stderr)
        sys.exit(1)

    if args.json:
        data = {
            "id": transcript.id,
            "language": transcript.language,
            "duration_sec": transcript.duration_sec,
            "text": transcript.text,
            "segments": [
                {
                    "speaker": s.speaker,
                    "text": s.text,
                    "start_sec": s.start_sec,
                    "end_sec": s.end_sec,
                    "confidence": s.confidence
                }
                for s in transcript.segments
            ],
            "audio_file_path": transcript.audio_file_path
        }
        if args.extract:
            from src.core.algorithmic_extractor import AlgorithmicPipeline

            extractor = AlgorithmicPipeline()
            actions = extractor.extract_action_items(transcript.text, transcript.language)
            keywords = extractor.extract_keywords(transcript.text, transcript.language)
            mindmap = extractor.generate_mindmap_markdown(transcript.id, transcript.text, transcript.language)
            data["extraction"] = {
                "action_items": actions,
                "keywords": keywords,
                "mindmap_markdown": mindmap
            }
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return

    print(f"\n✅ Transcription Completed [{transcript.language.upper()}] (Duration: {transcript.duration_sec:.1f}s)")
    if transcript.audio_file_path:
        print(f"📦 Compressed Opus saved to: {transcript.audio_file_path}")
    print(f"\n📝 Transcript:\n{transcript.text}")

    if transcript.segments:
        print(f"\n🗣️ Utterances ({len(transcript.segments)}):")
        for seg in transcript.segments:
            print(f"  [{seg.start_sec:.1f}s - {seg.end_sec:.1f}s] {seg.speaker}: {seg.text}")

    if args.extract:
        from src.core.algorithmic_extractor import AlgorithmicPipeline

        extractor = AlgorithmicPipeline()
        actions = extractor.extract_action_items(transcript.text, transcript.language)
        keywords = extractor.extract_keywords(transcript.text, transcript.language)
        mindmap = extractor.generate_mindmap_markdown(transcript.id, transcript.text, transcript.language)
        print(f"\n🔑 Top Keywords: {', '.join(keywords)}")
        print(f"\n🎯 Action Items ({len(actions)}):")
        for i, a in enumerate(actions, 1):
            print(f"  {i}. {a}")
        print("\n🧠 Mindmap Markdown:")
        print(mindmap)


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="voxvault",
        description="VoxVault: Lightweight, privacy-first local reflection and audio synthesis engine."
    )
    subparsers = parser.add_subparsers(dest="command", help="Available subcommands")

    # ingest-audio
    p_ingest = subparsers.add_parser("ingest-audio", help="Ingest audio file through VAD, Opus buffer, and STT")
    p_ingest.add_argument("input", help="Audio file path (WAV, MP3, Opus, Ogg, M4A, etc.)")
    p_ingest.add_argument("--lang", "-l", choices=["hu", "en", "de", "es"], default=None, help="Language code hint")
    p_ingest.add_argument("--silence-sec", "-s", type=float, default=5.0, help="VAD silence trigger threshold in seconds")
    p_ingest.add_argument("--output-opus", "-o", default=None, help="Optional output path to save 20kbps Opus compressed audio")
    p_ingest.add_argument("--json", action="store_true", help="Output transcript as JSON")
    p_ingest.add_argument("--extract", "-e", action="store_true", help="Automatically run AlgorithmicPipeline extraction on the resulting transcript")

    # extract
    p_extract = subparsers.add_parser("extract", help="Extract action items and mindmap from text/transcript")
    p_extract.add_argument("input", help="Transcript file path or text string")
    p_extract.add_argument("--lang", "-l", choices=["hu", "en", "de", "es"], default="en", help="Language code")
    p_extract.add_argument("--title", "-t", default=None, help="Reflection title")
    p_extract.add_argument("--json", action="store_true", help="Output results as JSON")

    # visualize
    p_vis = subparsers.add_parser("visualize", help="Generate SVG infographics from scenarios")
    p_vis.add_argument("--scenario", "-s", default="hu_phone_call", help="Scenario key")
    p_vis.add_argument("--template", "-t", choices=["client_meeting", "loud_thinking", "one_on_one", "sprint_planning", "auto"], default="auto", help="Template specialization (client_meeting, loud_thinking, one_on_one, sprint_planning, auto)")
    p_vis.add_argument("--all", "-a", action="store_true", help="Export all scenarios")
    p_vis.add_argument("--output", "-o", default=None, help="Output directory")
    p_vis.add_argument("--png", action="store_true", help="Also export headless PNG screenshot")

    # benchmark
    subparsers.add_parser("benchmark", help="Run multilingual extraction accuracy & latency benchmark")

    # serve
    p_serve = subparsers.add_parser("serve", help="Run local visualizer web server")
    p_serve.add_argument("--port", "-p", type=int, default=8080, help="HTTP port (default: 8080)")

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        sys.exit(0)

    if args.command == "ingest-audio":
        handle_ingest_audio(args)
    elif args.command == "extract":
        handle_extract(args)
    elif args.command == "visualize":
        handle_visualize(args)
    elif args.command == "benchmark":
        handle_benchmark(args)
    elif args.command == "serve":
        handle_serve(args)


if __name__ == "__main__":
    main()
