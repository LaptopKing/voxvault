# VoxVault 🎙️🧠

> **Fully local, privacy-first, lightweight voice-to-knowledge engine for continuous audio capture, loud thinking, and daily reflection on low-end hardware.**

---

## 🌟 Overview

**VoxVault** captures spontaneous verbal thinking, phone calls, and team meetings, instantly transforming messy speech into structured action items, hierarchical Markmap outlines, and executive visual Bento infographics — **100% on-device, with zero cloud dependencies and < 50MB RAM footprint**.

### Key Architectural Pillars
- **⚡ Zero-LLM Algorithmic Engine (< 2ms, 23MB RAM):** Classical multilingual NLP extracting commitments, deadlines, and core topics with 100% precision without running heavy generative models in the background.
- **🔒 True Local Privacy:** Voice notes and private client conversations never leave the device.
- **🎨 Bright Bento Visual Synthesis:** Replaces dreary dark terminal charts with lively, cheerful, publication-grade infographics on warm paper (`#FAF9F5`) and crisp SaaS (`#F8FAFC`) canvases with vibrant jewel-toned accents.
- **🗣️ Multilingual Native:** Embedded support for **Hungarian (HU)**, **English (EN)**, **German (DE)**, and **Spanish (ES)**.
- **🧠 Cephalo Second Brain Bridge:** Automatic vector synchronization with the user's permanent Cephalo memory engine at `/home/strider/Cephalo`.

---

## See It in Action

![VoxVault Bright Bento Infographic](docs/bento_preview.svg)

```text
$ python3 -m src.cli.main extract "Alice: We must keep all audio local for GDPR audit. Bob: I will benchmark whisper.cpp tiny by Friday noon." --lang en --title "Compliance Sync" --save --svg poster.svg

🎙️ === Compliance Sync (EN) ===

🔑 Top Keywords: alice, must, keep, all, audio, local

🎯 Action Items (2):
  1. Alice: We must keep all audio local for GDPR audit.
  2. Bob: I will benchmark whisper.cpp tiny by Friday noon.

🎨 Bento SVG (client_meeting): poster.svg
💾 Saved to vault: note-20261223-110620-07f895 (voxvault.db)

$ python3 -m src.cli.main vault search "whisper"
[EN] note-20261223-110620-07f895 | Compliance Sync (2 actions) | 2026-12-23T11:06:20.979430+00:00
```

---

## 🏛️ Architecture

```mermaid
flowchart TD
    subgraph AudioIngestion["🎙️ Audio Capture (Track 2)"]
        MIC[Continuous Microphone Stream] --> VAD[Energy / WebRTC VAD Silence Detector]
        VAD -->|Active Voice| RING[Audio Ring Buffer 20kbps Opus]
        VAD -->|8-10s Silence| ASR[whisper.cpp GGML / Whisper-Small]
    end

    subgraph DualEngine["⚙️ Synthesis Pipeline"]
        ASR --> RAW[Raw Spoken Transcript]
        RAW -->|Primary Path < 2ms| ENGA[Engine A: Algorithmic Extractor]
        RAW -->|Optional Batch| ENGB[Engine B: Local SLM / Qwen 0.5B]
        
        ENGA --> ACT[Action Items & Deadlines]
        ENGA --> KEY[Statistical Keywords]
        ENGA --> MAP[Hierarchical Markmap Markdown]
    end

    subgraph VisualStorage["🎨 Visual Synthesis & Storage (Track 3)"]
        ACT & KEY & MAP --> BENTO[Bright Bento Infographic Engine]
        BENTO --> SVG[1280x800 SVG Poster]
        BENTO --> WEB[Interactive Web Studio]
        
        ACT & MAP & SVG --> SQL[SQLite Vault]
        SQL --> CEPHALO[Cephalo Second Brain Sync]
    end
```

---

## 📊 Benchmark Results

Evaluated across real-world messy conversational transcripts (client calls, multi-speaker meetings, solitary loud thinking):

| Language | Scenario | Latency | Resident RAM | Action Item Precision |
| :--- | :--- | :---: | :---: | :---: |
| **HU** (Hungarian) | Solo Loud Thinking & System Design | `1.97 ms` | `23.8 MB` | **100.0%** |
| **HU** (Hungarian) | Client Phone Call & Audit Deadlines | `0.70 ms` | `23.8 MB` | **100.0%** |
| **EN** (English) | Multi-speaker Architecture Sync | `1.04 ms` | `23.8 MB` | **100.0%** |
| **DE** (German) | Edge AI Brainstorming Session | `0.87 ms` | `23.8 MB` | **100.0%** |
| **ES** (Spanish) | Voice Memo on Privacy & Search | `0.77 ms` | `23.8 MB` | **100.0%** |
| **Average** | **Multilingual Organic Corpus** | **`1.07 ms`** | **`23.8 MB`** | **`100.0%`** |

---

## 🚀 Quickstart

### 1. Installation
VoxVault requires Python 3.9+ and relies almost exclusively on the Python Standard Library.
```bash
git clone https://github.com/LaptopKing/voxvault.git
cd voxvault

# Install minimal profiling dependency
pip install -r requirements.txt
```

### 2. Run the Benchmark
Verify that your local system achieves < 2ms extraction latency:
```bash
python3 -m src.cli.main benchmark
```

### 3. Extract Actions, Save to Vault & Synthesize a Bento Poster
```bash
# Hungarian voice note
python3 -m src.cli.main extract "Meg kell írnom az Opus tömörítőt péntekig." --lang hu

# English meeting note -> extract + save to SQLite Vault + export Bright Bento SVG
python3 -m src.cli.main extract "Alice: We must keep audio local. Bob: I will ship the staging server by tomorrow noon." \
  --lang en --title "Staging Sync" --save --svg output/staging.svg

# Search and inspect saved notes in the local SQLite Vault
python3 -m src.cli.main vault list
python3 -m src.cli.main vault search "staging"
python3 -m src.cli.main vault export <note_id> --svg output/reexport.svg
```

### 4. Generate Bright Infographic Posters
```bash
# Synthesize a Bento SVG directly from any custom transcript text
python3 -m src.cli.main visualize --text "Sprint planning backlog. Blocker: Opus latency. I will fix it by Thursday." \
  --lang en --title "Sprint 44" --output output/sprint44.svg

# Generate a specific scenario SVG
python3 -m src.cli.main visualize --scenario hu_phone_call --output output/visual

# Export all multilingual scenario posters
python3 -m src.cli.main visualize --all --output output/visual
```

### 5. Launch the Interactive Web Studio (with Live Composer & Vault)
```bash
python3 -m src.cli.main serve --port 8080
# Open http://127.0.0.1:8080 and click "✨ Try Your Own Note" to synthesize any transcript live
# Local API: POST /api/synthesize | GET /api/notes?q=... | GET /api/notes/<id>
```

---

## 📂 Repository Structure

```
voxvault/
├── src/
│   ├── core/              # Domain models and Algorithmic Extractor (< 2ms)
│   ├── audio/             # VAD silence slicing, Opus ring buffer, STT interfaces (Track 2)
│   ├── visual/            # Bright Bento engine, SVG utilities, scenarios (Track 3)
│   ├── storage/           # SQLite vault & Cephalo second brain bridge
│   └── cli/               # Zero-dependency command-line interface
├── web/
│   └── index.html         # Interactive visualizer studio with light/dark/tree toggle
├── tests/
│   ├── fixtures/          # Multilingual conversational benchmark samples (HU, EN, DE, ES)
│   ├── test_algorithmic_extractor.py
│   ├── test_visual_engine.py
│   ├── test_audio_stubs.py
│   └── test_storage.py
├── pyproject.toml         # Modern packaging configuration
├── requirements.txt       # Minimal dependencies (psutil)
├── AGENTS.md              # Architectural invariants and track coordination
└── README.md              # Project documentation
```

---

## 🧪 Testing

Run the automated test suite:
```bash
PYTHONPATH=. python3 -m unittest discover tests
```
*Current test suite: 60 tests passing in < 2 seconds.*

---

## 📄 License
MIT License. Free, open, and local-first.
