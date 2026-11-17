# AGENTS.md — Plaud Replica Architectural Invariants & Guidelines

## 1. Project Mission & Core Invariants
**Plaud Replica** is a fully local, privacy-first, lightweight alternative to Plaud Note for continuous audio capture, loud thinking, and daily reflection on low-end hardware.

### Mandatory System Invariants
1. **Low-Memory Footprint (< 50MB RAM):**
   - The resident background process MUST stay strictly under **50MB RSS RAM**.
   - The extraction pipeline executes in **< 2ms** with ~**23MB RAM** footprint (Zero-LLM classical NLP).
   - Never introduce heavy generative models (7B/3B parameters) into the continuous background path. Heavy models trigger OS OOM/Jetsam kills and battery drain.
2. **100% On-Device & Privacy-First:**
   - Zero cloud API calls. All audio capture, VAD silence slicing, transcription, summarization, and visual synthesis run locally.
   - User voice notes, client calls, and raw reflection thoughts never leave the machine.
3. **Dual-Engine Synthesis Architecture:**
   - **Engine A (Algorithmic / Zero-LLM):** Rule-based multilingual modal intent extraction, statistical keyword weighting, and Markmap hierarchical outline generation. Always available, instantaneous, deterministic.
   - **Engine B (Quantized SLM / whisper.cpp):** Optional, batch-executed quantized local models (e.g. Qwen 0.5B, whisper.cpp GGML) for deep conversational narrative synthesis when plugged into power.
4. **Visual Synthesis Aesthetic Invariant (Bright Bento Hub-and-Spoke):**
   - **NO DARK GAMER OBSIDIAN:** The dark terminal/gamer console aesthetic is strictly forbidden.
   - **Canvases:** Lively, bright, cheerful canvases — Warm Paper (`#FAF9F5`), Crisp Modern SaaS (`#F8FAFC`), or porcelain white (`#FFFFFF`).
   - **Cards & Islands:** Pure white cards with whisper-soft pastel card tints (`#EFF6FF`, `#ECFDF5`, `#FFFBEB`, `#FFF1F2`).
   - **Accents:** Vibrant jewel-toned accents: Royal Indigo (`#4F46E5`), Cobalt (`#2563EB`), Emerald (`#10B981`), Amber Gold (`#F59E0B`), Coral Rose (`#F43F5E`), Electric Cyan (`#0284C7`).
   - **Topology:** Organic Bento Grid + Hub-and-Spoke Topology with curved cubic bezier conduits, participant avatar badges, and 3-second scannability.
5. **Anti-Slop Software Philosophy:**
   - Functions fit on 1-2 screens, maximum 3 levels of indentation, early returns, self-evident code without narrative comments explaining basic syntax.
   - Minimal indirection; prefer standard library modules (`dataclasses`, `sqlite3`, `argparse`, `re`, `collections`) over heavy dependency trees.
6. **Cephalo Second Brain Bridge:**
   - Native export and sync with `/home/strider/Cephalo` via `src/storage/cephalo_sync.py` to preserve long-term cognitive continuity.

---

## 2. Directory Layout & Module Ownership

| Directory | Purpose | Primary Track / Owner |
| :--- | :--- | :--- |
| `src/core/` | Domain models, schemas, algorithmic extractor (`<2ms`, 100% precision) | Foundation (Track 1) |
| `src/audio/` | VAD silence detection, Opus ring buffer, STT interfaces | Audio Pipeline (Track 2) |
| `src/visual/` | Bento infographic layout engines, SVG generation, templates | Templates & Visuals (Track 3) |
| `src/storage/` | SQLite database vault, FTS search, Cephalo second brain sync | Foundation (Track 1) |
| `src/cli/` | CLI commands (`extract`, `visualize`, `benchmark`, `serve`) | Foundation (Track 1) |
| `web/` | Interactive Studio viewer (`index.html`) with Bento preview | Visuals (Track 3) |
| `tests/` | Unit and integration test suites, fixtures | All Tracks |

---

## 3. Work Breakdown & Multi-Track Roadmap

### Track 1: Repository Foundation (COMPLETED)
- Scaffolding, directory structure, pyproject.toml, requirements.txt, .gitignore.
- Porting algorithmic extractor, bright hybrid visual engine, test fixtures, web studio.
- Validated unit test suite (12 passing tests, 0.009s execution).

### Track 2: Audio Ingestion Pipeline (NEXT)
- Implement concrete VAD silence slicing (30ms chunks, 8-10s silence detection).
- Build 20kbps Opus compression pipeline (< 2.5 KB/sec storage).
- Integrate local `whisper.cpp` / GGML models with fallback to energy VAD.

### Track 3: Template Specializations (NEXT)
- Create specialized Bento infographic templates for:
  1. **Client Meeting**: Dual-participant balance, strict requirements, audit constraints, milestones.
  2. **Solo Loud Thinking**: Stream-of-consciousness wanderings, self-corrections, core breakthrough hub.
  3. **1-on-1 Feedback**: Strengths, growth areas, mutual commitments.
  4. **Sprint Planning**: Feature scopes, velocity, blockers, deadlines.
- Interactive HTML studio enhancements.

---

## 4. Verification Commands
Before declaring tasks complete or pushing code:
```bash
# Run unit test suite
PYTHONPATH=. python3 -m unittest discover tests

# Run algorithmic benchmark
PYTHONPATH=. python3 -m src.cli.main benchmark

# Test visual infographic generation
PYTHONPATH=. python3 -m src.cli.main visualize --all --output output/visual
```
