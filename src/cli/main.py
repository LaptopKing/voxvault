# -*- coding: utf-8 -*-
"""
VoxVault Command Line Interface.
Zero external CLI dependencies (pure argparse), fast startup (< 30ms).
"""

import argparse
import http.server
import json
import os
import subprocess
import sys
import urllib.parse
from datetime import datetime
from typing import Any, Dict, Optional

_MAX_SYNTHESIS_BODY_BYTES = 262_144
_VALID_LANGS = ("hu", "en", "de", "es")
_VALID_TEMPLATES = ("auto", "client_meeting", "loud_thinking", "one_on_one", "sprint_planning")


def _read_text_or_file(raw_input: str) -> str:
    """Read UTF-8 text from a file path if it exists, otherwise return raw_input."""
    if os.path.isdir(raw_input):
        print(f"Error: Expected a transcript file or text string, got directory '{raw_input}'", file=sys.stderr)
        sys.exit(1)
    if os.path.isfile(raw_input):
        try:
            with open(raw_input, "r", encoding="utf-8") as f:
                return f.read()
        except (UnicodeDecodeError, OSError) as exc:
            print(f"Error: Failed to read transcript file '{raw_input}': {exc}", file=sys.stderr)
            sys.exit(1)
    return raw_input


def handle_extract(args: argparse.Namespace) -> None:
    """Extract action items, keywords, and mindmap markdown from a transcript."""
    from src.core.algorithmic_extractor import AlgorithmicPipeline

    text = _read_text_or_file(args.input)
    title = args.title or "Spoken Reflection"
    lang = args.lang or "en"
    save_to_vault = bool(getattr(args, "save", False))
    svg_out = getattr(args, "svg", None)
    template_choice = getattr(args, "template", "auto")
    db_path = getattr(args, "db", "voxvault.db")

    note_id: Optional[str] = None
    chosen_template: Optional[str] = None
    svg_path: Optional[str] = None
    saved = False

    if save_to_vault or svg_out:
        from src.storage.sqlite_vault import SqliteVault
        from src.visual.templates import TemplateEngine
        from src.visual.transcript_adapter import synthesize_from_text

        synth = synthesize_from_text(text=text, title=title, lang=lang, template=template_choice)
        actions = synth["action_items"]
        keywords = synth["keywords"]
        mindmap = synth["mindmap_markdown"]
        note = synth["note"]
        note_id = note.id
        chosen_template = synth["template"]
        if svg_out:
            svg_path = TemplateEngine.export_svg(synth["svg"], svg_out)
        if save_to_vault:
            SqliteVault(db_path).save_note(note)
            saved = True
    else:
        pipeline = AlgorithmicPipeline()
        actions = pipeline.extract_action_items(text, lang)
        keywords = pipeline.extract_keywords(text, lang)
        mindmap = pipeline.generate_mindmap_markdown(title, text, lang)

    if args.json:
        result: Dict[str, Any] = {
            "title": title,
            "language": lang,
            "actions_count": len(actions),
            "action_items": actions,
            "keywords": keywords,
            "mindmap_markdown": mindmap,
        }
        if note_id is not None:
            result.update({
                "note_id": note_id,
                "template": chosen_template,
                "svg_path": svg_path,
                "saved": saved,
            })
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(f"\n🎙️ === {title} ({lang.upper()}) ===")
        print(f"\n🔑 Top Keywords: {', '.join(keywords)}")
        print(f"\n🎯 Action Items ({len(actions)}):")
        for i, a in enumerate(actions, 1):
            print(f"  {i}. {a}")
        if svg_path:
            print(f"\n🎨 Bento SVG ({chosen_template}): {svg_path}")
        if saved:
            print(f"💾 Saved to vault: {note_id} ({db_path})")
        print("\n🧠 Mindmap Markdown:")
        print(mindmap)


def handle_visualize(args: argparse.Namespace) -> None:
    """Generate SVG infographic for a scenario, custom text, or export all scenarios."""
    from src.visual.scenarios import SCENARIO_DATA
    from src.visual.templates import TemplateEngine, TemplateFactory

    out_dir = args.output or os.path.join(os.getcwd(), "output", "visual")
    template_choice = getattr(args, "template", "auto")
    raw_text_arg = getattr(args, "text", None)

    if raw_text_arg is not None:
        from src.storage.sqlite_vault import SqliteVault
        from src.visual.transcript_adapter import synthesize_from_text

        transcript_text = _read_text_or_file(raw_text_arg)
        title = getattr(args, "title", None) or "Spoken Reflection"
        lang = getattr(args, "lang", None) or "en"
        synth = synthesize_from_text(text=transcript_text, title=title, lang=lang, template=template_choice)
        t_name = synth["template"]
        svg = synth["svg"]
        if args.output and args.output.lower().endswith(".svg"):
            out_path = args.output
        else:
            os.makedirs(out_dir, exist_ok=True)
            out_path = os.path.join(out_dir, f"infographic_custom_{t_name}.svg")
        saved_path = TemplateEngine.export_svg(svg, out_path)
        print(f"Generated Bright Infographic SVG ({t_name}): {saved_path} ({len(svg)} bytes)")
        if getattr(args, "save", False):
            db_path = getattr(args, "db", "voxvault.db")
            SqliteVault(db_path).save_note(synth["note"])
            print(f"Saved note to vault: {synth['note'].id} ({db_path})")
        if getattr(args, "png", False):
            png_path = os.path.splitext(saved_path)[0] + ".png"
            res = TemplateEngine.export_png(svg, png_path)
            if res:
                print(f"Generated Headless PNG ({t_name}): {png_path}")
        return

    os.makedirs(out_dir, exist_ok=True)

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


def handle_vault(args: argparse.Namespace) -> None:
    """Inspect, search, and export notes stored in the local SQLite vault."""
    from src.storage.sqlite_vault import SqliteVault
    from src.visual.templates import TemplateEngine
    from src.visual.transcript_adapter import synthesize_from_text

    db_path = args.db or "voxvault.db"
    vault = SqliteVault(db_path)
    action = args.vault_action

    if action == "list":
        rows = vault.list_notes(limit=args.limit)
        if args.json:
            print(json.dumps({"notes": rows}, indent=2, ensure_ascii=False))
            return
        if not rows:
            print(f"Vault '{db_path}' is empty.")
            return
        for r in rows:
            print(f"[{r['language'].upper()}] {r['id']} | {r['title']} ({r.get('action_count', 0)} actions) | {r['created_at']}")
        return

    if action == "search":
        rows = vault.search_notes(args.query, limit=args.limit)
        if args.json:
            print(json.dumps({"query": args.query, "notes": rows}, indent=2, ensure_ascii=False))
            return
        if not rows:
            print(f"No notes matching '{args.query}' in '{db_path}'.")
            return
        for r in rows:
            print(f"[{r['language'].upper()}] {r['id']} | {r['title']} ({r.get('action_count', 0)} actions) | {r['created_at']}")
        return

    if action == "show":
        note = vault.get_note(args.note_id)
        if not note:
            print(f"Error: Note '{args.note_id}' not found in '{db_path}'.", file=sys.stderr)
            sys.exit(1)
        if args.json:
            payload = {
                "id": note.id,
                "title": note.title,
                "language": note.language,
                "category": note.category,
                "transcript": note.transcript,
                "summary": note.summary,
                "mindmap_markdown": note.mindmap_markdown,
                "has_svg": bool(note.infographic_svg),
                "action_items": [
                    {
                        "text": a.text,
                        "owner": a.owner,
                        "deadline": a.deadline,
                        "priority": a.priority,
                        "completed": a.completed,
                    }
                    for a in note.action_items
                ],
                "metadata": note.metadata,
                "created_at": note.created_at.isoformat(),
            }
            print(json.dumps(payload, indent=2, ensure_ascii=False))
            return
        print(f"\n=== {note.title} [{note.language.upper()}] ({note.id}) ===")
        print(f"Category: {note.category} | Created: {note.created_at.isoformat()}")
        print(f"\nAction Items ({len(note.action_items)}):")
        for i, a in enumerate(note.action_items, 1):
            owner = f"@{a.owner} " if a.owner else ""
            dl = f" [{a.deadline}]" if a.deadline else ""
            print(f"  {i}. {owner}{a.text}{dl}")
        print(f"\nTranscript:\n{note.transcript}")
        if note.mindmap_markdown:
            print(f"\nMindmap:\n{note.mindmap_markdown}")
        return

    if action == "export":
        note = vault.get_note(args.note_id)
        if not note:
            print(f"Error: Note '{args.note_id}' not found in '{db_path}'.", file=sys.stderr)
            sys.exit(1)
        svg = note.infographic_svg
        if not svg:
            synth = synthesize_from_text(
                text=note.transcript,
                title=note.title,
                lang=note.language,
                category=note.category,
                note_id=note.id,
            )
            svg = synth["svg"]
        out_path = TemplateEngine.export_svg(svg, args.svg)
        print(f"Exported SVG for '{note.id}': {out_path} ({len(svg)} bytes)")
        return


def _make_studio_handler(web_dir: str, db_path: str):
    """Create a SimpleHTTPRequestHandler subclass with local Vault & synthesis API routes."""

    class VoxVaultStudioHandler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=web_dir, **kwargs)

        def log_message(self, format: str, *args) -> None:
            return

        def _send_json(self, status: int, payload: Dict[str, Any]) -> None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            parsed = urllib.parse.urlparse(self.path)
            if parsed.path == "/api/notes":
                from src.storage.sqlite_vault import SqliteVault

                qs = urllib.parse.parse_qs(parsed.query)
                query = (qs.get("q") or [""])[0]
                vault = SqliteVault(db_path)
                notes = vault.search_notes(query) if query.strip() else vault.list_notes()
                self._send_json(200, {"notes": notes})
                return

            if parsed.path.startswith("/api/notes/"):
                from src.storage.sqlite_vault import SqliteVault

                note_id = urllib.parse.unquote(parsed.path[len("/api/notes/"):]).strip("/")
                if not note_id:
                    self._send_json(400, {"error": "Missing note id"})
                    return
                note = SqliteVault(db_path).get_note(note_id)
                if not note:
                    self._send_json(404, {"error": "Note not found"})
                    return
                self._send_json(200, {
                    "id": note.id,
                    "title": note.title,
                    "language": note.language,
                    "category": note.category,
                    "transcript": note.transcript,
                    "mindmap_markdown": note.mindmap_markdown,
                    "svg": note.infographic_svg or "",
                    "action_items": [
                        {
                            "text": a.text,
                            "owner": a.owner,
                            "deadline": a.deadline,
                            "priority": a.priority,
                        }
                        for a in note.action_items
                    ],
                    "metadata": note.metadata,
                    "created_at": note.created_at.isoformat(),
                })
                return

            super().do_GET()

        def do_POST(self) -> None:
            parsed = urllib.parse.urlparse(self.path)
            if parsed.path != "/api/synthesize":
                self._send_json(404, {"error": "Endpoint not found"})
                return

            raw_len = self.headers.get("Content-Length")
            try:
                content_length = int(raw_len) if raw_len is not None else -1
            except ValueError:
                self._send_json(400, {"error": "Invalid Content-Length"})
                return
            if content_length < 0:
                self._send_json(400, {"error": "Missing Content-Length"})
                return
            if content_length > _MAX_SYNTHESIS_BODY_BYTES:
                self._send_json(413, {"error": f"Payload exceeds {_MAX_SYNTHESIS_BODY_BYTES} bytes"})
                return

            raw_body = self.rfile.read(content_length)
            try:
                payload = json.loads(raw_body.decode("utf-8"))
            except (UnicodeDecodeError, ValueError):
                self._send_json(400, {"error": "Malformed JSON body"})
                return
            if not isinstance(payload, dict):
                self._send_json(400, {"error": "Expected JSON object"})
                return

            text = payload.get("text")
            if not isinstance(text, str) or not text.strip():
                self._send_json(400, {"error": "Field 'text' must be a non-empty string"})
                return

            lang = str(payload.get("lang") or "en").lower().strip()
            if lang not in _VALID_LANGS:
                self._send_json(400, {"error": f"Invalid language '{lang}'. Allowed: {', '.join(_VALID_LANGS)}"})
                return

            template = str(payload.get("template") or "auto").lower().strip()
            if template not in _VALID_TEMPLATES:
                self._send_json(400, {"error": f"Invalid template '{template}'."})
                return

            title = str(payload.get("title") or "Spoken Reflection").strip()[:120] or "Spoken Reflection"
            save_flag = bool(payload.get("save", False))

            from src.storage.sqlite_vault import SqliteVault
            from src.visual.transcript_adapter import synthesize_from_text

            synth = synthesize_from_text(text=text, title=title, lang=lang, template=template)
            note = synth["note"]
            if save_flag:
                SqliteVault(db_path).save_note(note)

            self._send_json(200, {
                "id": note.id,
                "title": note.title,
                "language": note.language,
                "template": synth["template"],
                "latency_ms": synth["latency_ms"],
                "keywords": synth["keywords"],
                "action_items": synth["action_items"],
                "mindmap_markdown": synth["mindmap_markdown"],
                "svg": synth["svg"],
                "saved": save_flag,
            })

    return VoxVaultStudioHandler


def create_studio_server(port: int, web_dir: str, db_path: str = "voxvault.db") -> http.server.ThreadingHTTPServer:
    """Create a local-only ThreadingHTTPServer serving the studio UI and live synthesis API."""
    handler_cls = _make_studio_handler(web_dir=web_dir, db_path=db_path)
    return http.server.ThreadingHTTPServer(("127.0.0.1", port), handler_cls)


def handle_serve(args: argparse.Namespace) -> None:
    """Start local web server serving interactive visualizer and live synthesis API."""
    web_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "web")
    if not os.path.isdir(web_dir):
        print(f"Error: Web studio directory not found at '{web_dir}'", file=sys.stderr)
        sys.exit(1)
    port = 8080 if args.port is None else args.port
    if port < 1 or port > 65535:
        print(f"Error: Invalid port {port}. Must be between 1 and 65535.", file=sys.stderr)
        sys.exit(1)
    db_path = getattr(args, "db", "voxvault.db")
    try:
        with create_studio_server(port=port, web_dir=web_dir, db_path=db_path) as httpd:
            print(f"🌐 VoxVault Studio running at http://127.0.0.1:{port}")
            print(f"⚡ Live API: POST /api/synthesize | GET /api/notes (vault: {db_path})")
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
    p_extract.add_argument("--template", choices=list(_VALID_TEMPLATES), default="auto", help="Bento template for --svg/--save")
    p_extract.add_argument("--svg", default=None, help="Optional output path to export Bright Bento SVG")
    p_extract.add_argument("--save", action="store_true", help="Save extracted note and SVG to local SQLite vault")
    p_extract.add_argument("--db", default="voxvault.db", help="SQLite vault database path (default: voxvault.db)")
    p_extract.add_argument("--json", action="store_true", help="Output results as JSON")

    # visualize
    p_vis = subparsers.add_parser("visualize", help="Generate SVG infographics from scenarios or custom text")
    p_vis.add_argument("--scenario", "-s", default="hu_phone_call", help="Scenario key")
    p_vis.add_argument("--text", default=None, help="Custom transcript text or file path to synthesize into a Bento SVG")
    p_vis.add_argument("--lang", "-l", choices=["hu", "en", "de", "es"], default="en", help="Language code for --text")
    p_vis.add_argument("--title", default=None, help="Poster title for --text")
    p_vis.add_argument("--save", action="store_true", help="Save synthesized note to local SQLite vault (with --text)")
    p_vis.add_argument("--db", default="voxvault.db", help="SQLite vault database path (default: voxvault.db)")
    p_vis.add_argument("--template", "-t", choices=["client_meeting", "loud_thinking", "one_on_one", "sprint_planning", "auto"], default="auto", help="Template specialization (client_meeting, loud_thinking, one_on_one, sprint_planning, auto)")
    p_vis.add_argument("--all", "-a", action="store_true", help="Export all scenarios")
    p_vis.add_argument("--output", "-o", default=None, help="Output directory (or .svg file path with --text)")
    p_vis.add_argument("--png", action="store_true", help="Also export headless PNG screenshot")

    # vault
    p_vault = subparsers.add_parser("vault", help="List, search, inspect, and export notes in the local SQLite vault")
    vault_sub = p_vault.add_subparsers(dest="vault_action", required=True, help="Vault actions")
    pv_list = vault_sub.add_parser("list", help="List recent notes in vault")
    pv_list.add_argument("--db", default="voxvault.db", help="SQLite vault database path")
    pv_list.add_argument("--limit", type=int, default=20, help="Max notes to return")
    pv_list.add_argument("--json", action="store_true", help="Output JSON")

    pv_search = vault_sub.add_parser("search", help="Search notes by keyword")
    pv_search.add_argument("query", help="Search query")
    pv_search.add_argument("--db", default="voxvault.db", help="SQLite vault database path")
    pv_search.add_argument("--limit", type=int, default=20, help="Max notes to return")
    pv_search.add_argument("--json", action="store_true", help="Output JSON")

    pv_show = vault_sub.add_parser("show", help="Show full details of a saved note")
    pv_show.add_argument("note_id", help="Note ID")
    pv_show.add_argument("--db", default="voxvault.db", help="SQLite vault database path")
    pv_show.add_argument("--json", action="store_true", help="Output JSON")

    pv_export = vault_sub.add_parser("export", help="Export a saved note as a Bright Bento SVG")
    pv_export.add_argument("note_id", help="Note ID")
    pv_export.add_argument("--svg", required=True, help="Destination SVG path")
    pv_export.add_argument("--db", default="voxvault.db", help="SQLite vault database path")

    # benchmark
    subparsers.add_parser("benchmark", help="Run multilingual extraction accuracy & latency benchmark")

    # serve
    p_serve = subparsers.add_parser("serve", help="Run local visualizer web server with live synthesis API")
    p_serve.add_argument("--port", "-p", type=int, default=8080, help="HTTP port (default: 8080)")
    p_serve.add_argument("--db", default="voxvault.db", help="SQLite vault database path (default: voxvault.db)")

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
    elif args.command == "vault":
        handle_vault(args)
    elif args.command == "benchmark":
        handle_benchmark(args)
    elif args.command == "serve":
        handle_serve(args)


if __name__ == "__main__":
    main()
