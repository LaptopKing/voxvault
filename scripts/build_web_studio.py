# -*- coding: utf-8 -*-
"""
Build script to update web/index.html with:
- 4 Specialized Templates (Client Meeting, Solo Loud Thinking, 1-on-1 Alignment, Sprint Planning).
- Interactive inspection: zoom, pan, reset, copy SVG, export 2x Retina PNG.
- Pre-rendered SVG matrix across all scenarios and templates.
"""

import json
import os
import re

from src.visual.scenarios import SCENARIO_DATA
from src.visual.templates import TemplateEngine, TemplateFactory


def build_studio():
    web_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "web")
    index_path = os.path.join(web_dir, "index.html")

    # Read existing markdowns
    with open(index_path, "r", encoding="utf-8") as f:
        old_content = f.read()

    md_match = re.search(r'const MARKDOWNS = (\{.*?\});', old_content, re.DOTALL)
    markdowns = json.loads(md_match.group(1)) if md_match else {}

    # Render all combinations
    templates = TemplateFactory.list_templates()
    template_svgs = {}
    default_templates = {}

    for s_key, s_data in SCENARIO_DATA.items():
        template_svgs[s_key] = {}
        default_templates[s_key] = TemplateFactory.detect_template(s_data)
        for t_key in templates:
            svg = TemplateEngine.render(t_key, s_data)
            template_svgs[s_key][t_key] = svg

    template_svgs_json = json.dumps(template_svgs, ensure_ascii=False)
    default_templates_json = json.dumps(default_templates, ensure_ascii=False)
    markdowns_json = json.dumps(markdowns, ensure_ascii=False)

    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>VoxVault Studio — Bright Bento Visual Synthesis</title>
  <style>
    :root {{
      --bg: #f8fafc;
      --card-bg: #ffffff;
      --border: #e2e8f0;
      --border-focus: #bfdbfe;
      --text-main: #0f172a;
      --text-muted: #64748b;
      --accent-blue: #2563eb;
      --accent-coral: #f43f5e;
      --accent-amber: #d97706;
      --accent-green: #10b981;
      --accent-indigo: #4f46e5;
    }}

    * {{
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }}

    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
      background: var(--bg);
      color: var(--text-main);
      overflow: hidden;
      height: 100vh;
      display: flex;
      flex-direction: column;
    }}

    /* Top Navigation Header */
    header {{
      background: #ffffff;
      border-bottom: 1px solid var(--border);
      padding: 10px 20px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-shrink: 0;
      z-index: 20;
      box-shadow: 0 1px 4px rgba(0, 0, 0, 0.03);
      gap: 16px;
    }}

    .brand {{
      display: flex;
      align-items: center;
      gap: 10px;
      flex-shrink: 0;
    }}

    .brand-badge {{
      background: linear-gradient(135deg, #2563eb, #4f46e5);
      color: white;
      padding: 4px 10px;
      border-radius: 6px;
      font-size: 11px;
      font-weight: 800;
      letter-spacing: 0.6px;
      text-transform: uppercase;
      box-shadow: 0 2px 8px rgba(37, 99, 235, 0.25);
    }}

    .brand-title {{
      font-size: 14px;
      font-weight: 800;
      color: #0f172a;
    }}

    /* Controls Bar: Templates & Scenarios */
    .nav-center {{
      display: flex;
      align-items: center;
      gap: 12px;
      flex-wrap: wrap;
    }}

    .section-label {{
      font-size: 10.5px;
      font-weight: 800;
      color: #94a3b8;
      text-transform: uppercase;
      letter-spacing: 0.6px;
    }}

    .pill-group {{
      display: flex;
      gap: 4px;
      background: #f1f5f9;
      padding: 3px;
      border-radius: 10px;
      border: 1px solid var(--border);
    }}

    .pill-btn {{
      background: transparent;
      border: none;
      color: var(--text-muted);
      padding: 5px 12px;
      border-radius: 7px;
      font-size: 11.5px;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.15s ease;
      display: flex;
      align-items: center;
      gap: 5px;
      white-space: nowrap;
    }}

    .pill-btn:hover {{
      color: var(--text-main);
      background: rgba(255, 255, 255, 0.7);
    }}

    .pill-btn.active {{
      background: #ffffff;
      color: #1d4ed8;
      font-weight: 700;
      border: 1px solid #bfdbfe;
      box-shadow: 0 2px 6px rgba(0, 0, 0, 0.05);
    }}

    /* Template Specific Accents when Active */
    .pill-btn.active.tmpl-client {{
      color: #e11d48;
      border-color: #fecdd3;
    }}
    .pill-btn.active.tmpl-loud {{
      color: #d97706;
      border-color: #fde68a;
    }}
    .pill-btn.active.tmpl-one {{
      color: #059669;
      border-color: #a7f3d0;
    }}
    .pill-btn.active.tmpl-sprint {{
      color: #4f46e5;
      border-color: #c7d2fe;
    }}

    /* Right Action Tools */
    .top-actions {{
      display: flex;
      align-items: center;
      gap: 8px;
      flex-shrink: 0;
    }}

    .view-switcher {{
      display: flex;
      background: #f1f5f9;
      padding: 3px;
      border-radius: 8px;
      border: 1px solid var(--border);
    }}

    .view-btn {{
      background: transparent;
      border: none;
      color: var(--text-muted);
      padding: 5px 10px;
      border-radius: 6px;
      font-size: 11px;
      font-weight: 700;
      cursor: pointer;
      transition: all 0.15s ease;
    }}

    .view-btn.active {{
      background: #2563eb;
      color: white;
      box-shadow: 0 2px 6px rgba(37, 99, 235, 0.3);
    }}

    .btn-action {{
      background: #ffffff;
      border: 1px solid var(--border);
      color: #334155;
      padding: 6px 12px;
      border-radius: 6px;
      font-size: 11.5px;
      font-weight: 700;
      cursor: pointer;
      display: flex;
      align-items: center;
      gap: 5px;
      transition: all 0.15s;
      box-shadow: 0 1px 3px rgba(0, 0, 0, 0.02);
    }}

    .btn-action:hover {{
      background: #f8fafc;
      border-color: #94a3b8;
      color: #0f172a;
    }}

    .btn-action.primary {{
      background: linear-gradient(135deg, #2563eb, #1d4ed8);
      border-color: #1d4ed8;
      color: white;
      box-shadow: 0 2px 8px rgba(37, 99, 235, 0.25);
    }}

    .btn-action.primary:hover {{
      background: linear-gradient(135deg, #1d4ed8, #1e40af);
    }}

    /* Main Viewport Container */
    main {{
      flex: 1;
      position: relative;
      overflow: hidden;
      display: flex;
      background: #f8fafc;
    }}

    /* 1. Infographic View with Zoom & Pan */
    #infographic-view {{
      flex: 1;
      height: 100%;
      position: relative;
      overflow: hidden;
      cursor: grab;
      user-select: none;
      background: radial-gradient(#e2e8f0 1.2px, transparent 1.2px) 0 0 / 28px 28px, #faf9f5;
    }}

    #infographic-view:active {{
      cursor: grabbing;
    }}

    .canvas-stage {{
      position: absolute;
      top: 50%;
      left: 50%;
      transform-origin: center center;
      transition: transform 0.05s ease-out;
      width: 1280px;
      height: 800px;
      margin-left: -640px;
      margin-top: -400px;
      box-shadow: 0 25px 60px -15px rgba(15, 23, 42, 0.12), 0 0 0 1px rgba(15, 23, 42, 0.06);
      border-radius: 20px;
      overflow: hidden;
      background: #ffffff;
    }}

    .canvas-stage svg {{
      width: 100%;
      height: 100%;
      display: block;
      pointer-events: none;
    }}

    /* Floating Zoom Controls Bar */
    .floating-zoom-bar {{
      position: absolute;
      bottom: 24px;
      left: 24px;
      background: rgba(255, 255, 255, 0.95);
      backdrop-filter: blur(10px);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 4px 6px;
      display: flex;
      align-items: center;
      gap: 6px;
      z-index: 15;
      box-shadow: 0 6px 20px rgba(0, 0, 0, 0.06);
    }}

    .zoom-btn {{
      background: #f8fafc;
      border: 1px solid var(--border);
      color: #334155;
      width: 28px;
      height: 28px;
      border-radius: 6px;
      font-size: 14px;
      font-weight: 800;
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: center;
      transition: all 0.15s;
    }}

    .zoom-btn:hover {{
      background: #eff6ff;
      border-color: #bfdbfe;
      color: #1d4ed8;
    }}

    .zoom-level-text {{
      font-size: 11.5px;
      font-weight: 800;
      color: #475569;
      min-width: 44px;
      text-align: center;
    }}

    .zoom-reset-btn {{
      background: #f1f5f9;
      border: 1px solid var(--border);
      color: #475569;
      padding: 4px 8px;
      border-radius: 6px;
      font-size: 11px;
      font-weight: 700;
      cursor: pointer;
    }}

    .zoom-reset-btn:hover {{
      background: #ffffff;
      color: #0f172a;
    }}

    /* Floating Template Badge Indicator */
    .floating-template-indicator {{
      position: absolute;
      top: 20px;
      left: 24px;
      background: rgba(255, 255, 255, 0.95);
      backdrop-filter: blur(10px);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 6px 12px;
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 11.5px;
      color: #0f172a;
      z-index: 15;
      box-shadow: 0 4px 16px rgba(0, 0, 0, 0.04);
      pointer-events: none;
    }}

    .indicator-dot {{
      width: 8px;
      height: 8px;
      border-radius: 50%;
    }}

    /* 2. D3 Mind Map Tree View */
    #mindmap-tree-view {{
      flex: 1;
      height: 100%;
      position: relative;
      display: none;
      background: radial-gradient(#e2e8f0 1.2px, transparent 1.2px) 0 0 / 28px 28px, #f8fafc;
      overflow: hidden;
    }}

    svg.d3-tree-svg {{
      width: 100%;
      height: 100%;
      display: block;
      cursor: grab;
    }}

    svg.d3-tree-svg:active {{
      cursor: grabbing;
    }}

    .tree-link {{
      fill: none;
      stroke-linecap: round;
      transition: stroke 0.25s, stroke-width 0.25s;
    }}

    .tree-node {{
      cursor: pointer;
      user-select: none;
    }}

    .tree-node:hover rect {{
      filter: drop-shadow(0 4px 12px rgba(15, 23, 42, 0.12));
    }}

    /* Toast Notification */
    #toast {{
      position: fixed;
      bottom: 24px;
      left: 50%;
      transform: translateX(-50%) translateY(100px);
      background: #0f172a;
      color: #ffffff;
      padding: 10px 20px;
      border-radius: 8px;
      font-size: 12px;
      font-weight: 700;
      box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15);
      transition: transform 0.3s cubic-bezier(0.16, 1, 0.3, 1);
      z-index: 100;
      pointer-events: none;
    }}

    #toast.show {{
      transform: translateX(-50%) translateY(0);
    }}

    /* Try-It-Now Composer & Vault Drawer */
    .btn-action.try-now {{
      background: linear-gradient(135deg, #4f46e5, #7c3aed);
      border-color: #4f46e5;
      color: #ffffff;
      box-shadow: 0 2px 10px rgba(79, 70, 229, 0.28);
    }}

    .btn-action.try-now:hover {{
      background: linear-gradient(135deg, #4338ca, #6d28d9);
    }}

    #composer-drawer {{
      position: fixed;
      top: 56px;
      right: 0;
      bottom: 0;
      width: 420px;
      max-width: 96vw;
      background: #ffffff;
      border-left: 1px solid var(--border);
      box-shadow: -12px 0 36px rgba(15, 23, 42, 0.12);
      transform: translateX(100%);
      transition: transform 0.25s cubic-bezier(0.16, 1, 0.3, 1);
      z-index: 40;
      display: flex;
      flex-direction: column;
    }}

    #composer-drawer.open {{
      transform: translateX(0);
    }}

    .drawer-header {{
      padding: 14px 18px;
      border-bottom: 1px solid var(--border);
      display: flex;
      align-items: center;
      justify-content: space-between;
      background: #faf9f5;
    }}

    .drawer-title {{
      font-size: 13.5px;
      font-weight: 800;
      color: #0f172a;
    }}

    .drawer-close {{
      border: 1px solid var(--border);
      background: #ffffff;
      color: #475569;
      border-radius: 6px;
      width: 28px;
      height: 28px;
      font-weight: 800;
      cursor: pointer;
    }}

    .drawer-tabs {{
      display: flex;
      gap: 6px;
      padding: 10px 18px 0;
      border-bottom: 1px solid var(--border);
      background: #faf9f5;
    }}

    .drawer-tab {{
      border: none;
      background: transparent;
      color: #64748b;
      font-size: 12px;
      font-weight: 700;
      padding: 8px 12px;
      border-bottom: 2px solid transparent;
      cursor: pointer;
    }}

    .drawer-tab.active {{
      color: #4f46e5;
      border-bottom-color: #4f46e5;
    }}

    .drawer-body {{
      flex: 1;
      overflow-y: auto;
      padding: 16px 18px;
      display: flex;
      flex-direction: column;
      gap: 12px;
    }}

    .sample-chips {{
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
    }}

    .sample-chip {{
      background: #eff6ff;
      border: 1px solid #bfdbfe;
      color: #1d4ed8;
      border-radius: 999px;
      padding: 4px 10px;
      font-size: 11px;
      font-weight: 700;
      cursor: pointer;
    }}

    .sample-chip:hover {{
      background: #dbeafe;
    }}

    .field-label {{
      font-size: 11px;
      font-weight: 800;
      color: #475569;
      text-transform: uppercase;
      letter-spacing: 0.4px;
      margin-bottom: 4px;
      display: block;
    }}

    .field-input, .field-select, .field-textarea {{
      width: 100%;
      border: 1px solid #cbd5e1;
      border-radius: 8px;
      padding: 8px 10px;
      font-size: 12.5px;
      font-family: inherit;
      color: #0f172a;
      background: #ffffff;
    }}

    .field-textarea {{
      min-height: 132px;
      resize: vertical;
      line-height: 1.45;
    }}

    .field-row {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 10px;
    }}

    .save-check {{
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 12px;
      font-weight: 600;
      color: #334155;
      cursor: pointer;
    }}

    .result-strip {{
      background: #f8fafc;
      border: 1px solid #e2e8f0;
      border-radius: 10px;
      padding: 12px;
      display: flex;
      flex-direction: column;
      gap: 8px;
    }}

    .result-badge {{
      display: inline-block;
      background: #ecfdf5;
      color: #047857;
      border: 1px solid #a7f3d0;
      border-radius: 6px;
      padding: 3px 8px;
      font-size: 11px;
      font-weight: 800;
    }}

    .result-notice {{
      background: #fffbeb;
      border: 1px solid #fde68a;
      color: #92400e;
      border-radius: 8px;
      padding: 10px;
      font-size: 11.5px;
      line-height: 1.4;
    }}

    .kw-list {{
      display: flex;
      flex-wrap: wrap;
      gap: 5px;
    }}

    .kw-pill {{
      background: #eef2ff;
      color: #4338ca;
      border: 1px solid #c7d2fe;
      border-radius: 6px;
      padding: 2px 7px;
      font-size: 10.5px;
      font-weight: 700;
    }}

    .action-list {{
      padding-left: 16px;
      font-size: 11.5px;
      color: #334155;
      display: flex;
      flex-direction: column;
      gap: 4px;
    }}

    .vault-toolbar {{
      display: flex;
      gap: 8px;
    }}

    .vault-item {{
      width: 100%;
      text-align: left;
      background: #ffffff;
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 10px 12px;
      cursor: pointer;
      display: flex;
      flex-direction: column;
      gap: 4px;
      transition: border-color 0.15s, background 0.15s;
    }}

    .vault-item:hover {{
      background: #f8fafc;
      border-color: #93c5fd;
    }}

    .vault-item-title {{
      font-size: 12.5px;
      font-weight: 800;
      color: #0f172a;
    }}

    .vault-item-meta {{
      font-size: 11px;
      color: #64748b;
      display: flex;
      gap: 8px;
      align-items: center;
    }}

    .lang-pill {{
      background: #eff6ff;
      color: #1d4ed8;
      border-radius: 4px;
      padding: 1px 5px;
      font-size: 10px;
      font-weight: 800;
    }}
  </style>
</head>
<body>

  <!-- Top App Header -->
  <header>
    <div class="brand">
      <div class="brand-badge">VoxVault</div>
      <div class="brand-title">Bright Bento Studio</div>
    </div>

    <!-- Center Nav: Templates & Scenarios -->
    <div class="nav-center">
      <!-- Specialized Templates Switcher -->
      <span class="section-label">Template:</span>
      <div class="pill-group" id="template-tabs">
        <button class="pill-btn tmpl-client active" onclick="switchTemplate('client_meeting')">
          <span>🤝 Client Meeting</span>
        </button>
        <button class="pill-btn tmpl-loud" onclick="switchTemplate('loud_thinking')">
          <span>💡 Solo Loud Thinking</span>
        </button>
        <button class="pill-btn tmpl-one" onclick="switchTemplate('one_on_one')">
          <span>👥 1-on-1 Alignment</span>
        </button>
        <button class="pill-btn tmpl-sprint" onclick="switchTemplate('sprint_planning')">
          <span>⚡ Sprint Planning</span>
        </button>
      </div>

      <!-- Scenarios Switcher -->
      <span class="section-label" style="margin-left: 8px;">Scenario:</span>
      <div class="pill-group" id="scenario-tabs">
        <button class="pill-btn active" onclick="switchScenario('hu_phone_call')">🇭🇺 Telefonbeszélgetés</button>
        <button class="pill-btn" onclick="switchScenario('hu_loud_thinking')">🇭🇺 Hangos Gondolkodás</button>
        <button class="pill-btn" onclick="switchScenario('en_meeting')">🇬🇧 Architecture Sync</button>
        <button class="pill-btn" onclick="switchScenario('de_brainstorm')">🇩🇪 Edge KI Brainstorming</button>
        <button class="pill-btn" onclick="switchScenario('es_search')">🇪🇸 Búsqueda Offline</button>
      </div>
    </div>

    <!-- Right Actions & View Modes -->
    <div class="top-actions">
      <div class="view-switcher">
        <button id="btn-mode-infographic" class="view-btn active" onclick="switchMode('infographic')">☀️ Infographic</button>
        <button id="btn-mode-tree" class="view-btn" onclick="switchMode('tree')">🌳 Mind Tree</button>
      </div>

      <button id="btn-open-composer" class="btn-action try-now" onclick="toggleComposerDrawer()">
        <span>✨ Try Your Own Note</span>
      </button>

      <button class="btn-action primary" onclick="downloadPNG()">
        <span>📥 Download 2x PNG</span>
      </button>

      <button class="btn-action" onclick="downloadSVG()">
        <span>📄 Download SVG</span>
      </button>

      <button class="btn-action" onclick="copySVG()">
        <span>📋 Copy SVG</span>
      </button>
    </div>
  </header>

  <!-- Main Viewports -->
  <main>
    <!-- 1. Executive Infographic View with Interactive Zoom & Pan -->
    <div id="infographic-view">
      <!-- Floating Template Badge -->
      <div class="floating-template-indicator" id="template-indicator">
        <span class="indicator-dot" id="template-dot" style="background:#e11d48;"></span>
        <span id="template-desc">Template: <strong>Client Meeting & Non-Negotiables</strong></span>
      </div>

      <!-- Interactive Canvas Stage -->
      <div class="canvas-stage" id="canvas-stage">
        <!-- SVG Injected Dynamically -->
      </div>

      <!-- Floating Zoom Controls -->
      <div class="floating-zoom-bar">
        <button class="zoom-btn" onclick="zoomStep(-0.15)">−</button>
        <span class="zoom-level-text" id="zoom-text">100%</span>
        <button class="zoom-btn" onclick="zoomStep(0.15)">+</button>
        <button class="zoom-reset-btn" onclick="resetZoomAndPan()">Fit Screen</button>
      </div>
    </div>

    <!-- 2. Classic D3 Tree View -->
    <div id="mindmap-tree-view">
      <svg class="d3-tree-svg" id="d3-svg"></svg>
    </div>
  </main>

  <aside id="composer-drawer" aria-label="Live Composer and Local Vault">
    <div class="drawer-header">
      <div class="drawer-title">✨ Live Bento Synthesis</div>
      <button class="drawer-close" onclick="toggleComposerDrawer(false)" title="Close">✕</button>
    </div>
    <div class="drawer-tabs">
      <button id="tab-composer" class="drawer-tab active" onclick="switchDrawerTab('composer')">Live Composer</button>
      <button id="tab-vault" class="drawer-tab" onclick="switchDrawerTab('vault')">Local Vault</button>
    </div>

    <div id="pane-composer" class="drawer-body">
      <div>
        <span class="field-label">Quick Sample</span>
        <div class="sample-chips">
          <button class="sample-chip" onclick="loadSample('meeting')">Meeting</button>
          <button class="sample-chip" onclick="loadSample('solo')">Solo Idea</button>
          <button class="sample-chip" onclick="loadSample('one_on_one')">1-on-1</button>
          <button class="sample-chip" onclick="loadSample('sprint')">Sprint</button>
        </div>
      </div>

      <div>
        <label class="field-label" for="composer-title">Note Title</label>
        <input id="composer-title" class="field-input" type="text" placeholder="e.g. Q1 Mobile Architecture Sync">
      </div>

      <div class="field-row">
        <div>
          <label class="field-label" for="composer-lang">Language</label>
          <select id="composer-lang" class="field-select">
            <option value="en">EN (English)</option>
            <option value="hu">HU (Magyar)</option>
            <option value="de">DE (Deutsch)</option>
            <option value="es">ES (Español)</option>
          </select>
        </div>
        <div>
          <label class="field-label" for="composer-template">Template</label>
          <select id="composer-template" class="field-select">
            <option value="auto">Auto-Detect</option>
            <option value="client_meeting">Client Meeting</option>
            <option value="loud_thinking">Solo Loud Thinking</option>
            <option value="one_on_one">1-on-1 Alignment</option>
            <option value="sprint_planning">Sprint Planning</option>
          </select>
        </div>
      </div>

      <div>
        <label class="field-label" for="composer-text">Transcript / Voice Note (Ctrl+Enter)</label>
        <textarea id="composer-text" class="field-textarea" placeholder="Paste any call transcript, meeting notes, or spoken reflection..."></textarea>
      </div>

      <label class="save-check">
        <input id="composer-save" type="checkbox" checked>
        <span>Save to local SQLite Vault</span>
      </label>

      <button id="btn-synthesize" class="btn-action primary" style="justify-content:center; padding:10px;" onclick="synthesizeNote()">
        <span>⚡ Synthesize Bento (&lt;2ms)</span>
      </button>

      <div id="composer-result"></div>
    </div>

    <div id="pane-vault" class="drawer-body" style="display:none;">
      <div class="vault-toolbar">
        <input id="vault-search" class="field-input" type="text" placeholder="Search saved notes...">
        <button class="btn-action" onclick="loadVaultNotes()">Refresh</button>
      </div>
      <div id="vault-list" style="display:flex; flex-direction:column; gap:8px;"></div>
    </div>
  </aside>

  <div id="toast">SVG copied to clipboard!</div>

  <!-- Injected Precomputed Datasets -->
  <script>
    const TEMPLATE_SVGS = {template_svgs_json};
    const DEFAULT_TEMPLATES = {default_templates_json};
    const MARKDOWNS = {markdowns_json};

    const TEMPLATE_META = {{
      "client_meeting": {{
        name: "Client Meeting & Non-Negotiables",
        dotColor: "#e11d48",
        desc: "Kliens nem-alkuképes elvárások, döntési konszenzus és felelősök határidőkkel."
      }},
      "loud_thinking": {{
        name: "Solo Loud Thinking & Epiphany Hub",
        dotColor: "#d97706",
        desc: "38% Fő felismerés hub, kognitív dilemmák, trade-offs mátrix és számozott kísérletek."
      }},
      "one_on_one": {{
        name: "1-on-1 Feedback & Alignment",
        dotColor: "#059669",
        desc: "Közös északi csillag, erősségek elismerése, coaching és kölcsönös vállalások."
      }},
      "sprint_planning": {{
        name: "Sprint Planning & Technical Sync",
        dotColor: "#4f46e5",
        desc: "Sprint cél, feladat story pointok, technikai adósság és blokkolók mitigációval."
      }}
    }};

    let currentScenario = 'hu_phone_call';
    let currentTemplate = 'client_meeting';
    let currentMode = 'infographic';
    let isCustomActive = false;
    let customSvg = '';
    let customMarkdown = '';
    let customTitle = '';

    const SAMPLE_NOTES = {{
      meeting: {{
        title: 'Client Compliance & Audit Call',
        lang: 'en',
        template: 'auto',
        text: 'Alice: All recordings must stay 100% local for GDPR audit compliance. We cannot send voice notes to any cloud API. Bob: I will benchmark whisper.cpp tiny on our laptop by Friday noon. Alice: Please send the anonymized test set by tomorrow morning.'
      }},
      solo: {{
        title: 'Solo Reflection: Low-RAM Design',
        lang: 'en',
        template: 'auto',
        text: 'Loud thinking monologue on mobile memory limits. Running a 7B model in the background causes OS kills and battery drain. We should keep the resident daemon under 50MB RAM and trigger batch transcription only after 8 seconds of VAD silence. I need to prototype the 20kbps Opus ring buffer tomorrow.'
      }},
      one_on_one: {{
        title: 'Quarterly 1-on-1 Alignment',
        lang: 'en',
        template: 'auto',
        text: 'Sarah: Great coaching and mentoring during this release cycle. For your growth goals, let us focus on system design ownership and clear feedback loops. Alex: I will draft the architecture RFC by Wednesday and schedule our next check-in.'
      }},
      sprint: {{
        title: 'Sprint 44 Backlog Planning',
        lang: 'en',
        template: 'auto',
        text: 'Sprint planning and backlog sync. Velocity target is 42 story points. Blocker: Opus encoder latency spikes on old hardware. Maya: I must resolve the ring buffer overflow deliverable by Thursday. Let us sync on the MVP demo deadline Friday at noon.'
      }}
    }};

    // Pan & Zoom State
    let zoomLevel = 1.0;
    let panX = 0;
    let panY = 0;
    let isDragging = false;
    let startX = 0;
    let startY = 0;

    function init() {{
      setupPanAndZoom();
      const composerText = document.getElementById('composer-text');
      if (composerText) {{
        composerText.addEventListener('keydown', (e) => {{
          if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {{
            e.preventDefault();
            synthesizeNote();
          }}
        }});
      }}
      const vaultSearch = document.getElementById('vault-search');
      if (vaultSearch) {{
        vaultSearch.addEventListener('input', () => loadVaultNotes());
      }}
      fitToScreen();
      renderCurrentView();
    }}

    function toggleComposerDrawer(forceState) {{
      const drawer = document.getElementById('composer-drawer');
      const next = typeof forceState === 'boolean' ? forceState : !drawer.classList.contains('open');
      drawer.classList.toggle('open', next);
      if (next && document.getElementById('pane-vault').style.display !== 'none') {{
        loadVaultNotes();
      }}
    }}

    function switchDrawerTab(tab) {{
      const isComposer = tab === 'composer';
      document.getElementById('tab-composer').classList.toggle('active', isComposer);
      document.getElementById('tab-vault').classList.toggle('active', !isComposer);
      document.getElementById('pane-composer').style.display = isComposer ? 'flex' : 'none';
      document.getElementById('pane-vault').style.display = isComposer ? 'none' : 'flex';
      if (!isComposer) {{
        loadVaultNotes();
      }}
    }}

    function loadSample(key) {{
      const sample = SAMPLE_NOTES[key];
      if (!sample) return;
      document.getElementById('composer-title').value = sample.title;
      document.getElementById('composer-lang').value = sample.lang;
      document.getElementById('composer-template').value = sample.template;
      document.getElementById('composer-text').value = sample.text;
    }}

    function renderResultNotice(container, message) {{
      const box = document.createElement('div');
      box.className = 'result-notice';
      box.textContent = message;
      container.replaceChildren(box);
    }}

    function renderSynthesisResult(container, data) {{
      const strip = document.createElement('div');
      strip.className = 'result-strip';

      const badge = document.createElement('div');
      badge.className = 'result-badge';
      const savedLabel = data.saved ? ' • Saved to Vault' : '';
      badge.textContent = `⚡ ${{data.latency_ms}} ms • ${{data.template}}${{savedLabel}}`;
      strip.appendChild(badge);

      if (Array.isArray(data.keywords) && data.keywords.length > 0) {{
        const kwWrap = document.createElement('div');
        kwWrap.className = 'kw-list';
        for (const kw of data.keywords) {{
          const pill = document.createElement('span');
          pill.className = 'kw-pill';
          pill.textContent = kw;
          kwWrap.appendChild(pill);
        }}
        strip.appendChild(kwWrap);
      }}

      const actLabel = document.createElement('span');
      actLabel.className = 'field-label';
      actLabel.textContent = `Action Items (${{(data.action_items || []).length}})`;
      strip.appendChild(actLabel);

      if (Array.isArray(data.action_items) && data.action_items.length > 0) {{
        const ul = document.createElement('ul');
        ul.className = 'action-list';
        for (const item of data.action_items) {{
          const li = document.createElement('li');
          li.textContent = item;
          ul.appendChild(li);
        }}
        strip.appendChild(ul);
      }} else {{
        const empty = document.createElement('div');
        empty.style.fontSize = '11.5px';
        empty.style.color = '#64748b';
        empty.textContent = 'No explicit action triggers detected.';
        strip.appendChild(empty);
      }}

      container.replaceChildren(strip);
    }}

    async function synthesizeNote(templateOverride) {{
      const textEl = document.getElementById('composer-text');
      const titleEl = document.getElementById('composer-title');
      const langEl = document.getElementById('composer-lang');
      const tmplEl = document.getElementById('composer-template');
      const saveEl = document.getElementById('composer-save');
      const resultEl = document.getElementById('composer-result');
      const text = (textEl.value || '').trim();
      if (!text) {{
        renderResultNotice(resultEl, 'Enter a transcript or click a quick sample chip first.');
        return;
      }}
      const chosenTemplate = templateOverride || tmplEl.value || 'auto';
      const btn = document.getElementById('btn-synthesize');
      btn.disabled = true;
      try {{
        const resp = await fetch('/api/synthesize', {{
          method: 'POST',
          headers: {{ 'Content-Type': 'application/json' }},
          body: JSON.stringify({{
            title: titleEl.value.trim() || 'Spoken Reflection',
            lang: langEl.value,
            template: chosenTemplate,
            text,
            save: Boolean(saveEl.checked && !templateOverride)
          }})
        }});
        const data = await resp.json();
        if (!resp.ok) {{
          renderResultNotice(resultEl, data.error || 'Synthesis failed.');
          return;
        }}
        isCustomActive = true;
        customSvg = data.svg;
        customMarkdown = data.mindmap_markdown || '';
        customTitle = data.title || 'Custom Note';
        currentTemplate = data.template;
        tmplEl.value = data.template;
        document.querySelectorAll('#template-tabs .pill-btn').forEach(b => {{
          b.classList.toggle('active', b.getAttribute('onclick').includes(data.template));
        }});
        updateTemplateIndicator();
        renderResultNotice(resultEl, 'Rendering...');
        renderSynthesisResult(resultEl, data);
        renderCurrentView();
        fitToScreen();
      }} catch (err) {{
        renderResultNotice(
          resultEl,
          'Live API unavailable. Run "python3 -m src.cli.main serve --port 8080" and open http://127.0.0.1:8080 to synthesize custom notes locally.'
        );
      }} finally {{
        btn.disabled = false;
      }}
    }}

    async function loadVaultNotes() {{
      const listEl = document.getElementById('vault-list');
      const q = (document.getElementById('vault-search').value || '').trim();
      const url = q ? `/api/notes?q=${{encodeURIComponent(q)}}` : '/api/notes';
      try {{
        const resp = await fetch(url);
        if (!resp.ok) {{
          renderResultNotice(listEl, 'Failed to read local vault.');
          return;
        }}
        const data = await resp.json();
        const notes = data.notes || [];
        if (notes.length === 0) {{
          renderResultNotice(listEl, q ? `No notes matching "${{q}}".` : 'Vault is empty yet. Synthesize a note with "Save to local SQLite Vault" checked.');
          return;
        }}
        const frag = document.createDocumentFragment();
        for (const n of notes) {{
          const card = document.createElement('button');
          card.className = 'vault-item';
          card.onclick = () => openVaultNote(n.id);

          const t = document.createElement('div');
          t.className = 'vault-item-title';
          t.textContent = n.title;

          const meta = document.createElement('div');
          meta.className = 'vault-item-meta';
          const lp = document.createElement('span');
          lp.className = 'lang-pill';
          lp.textContent = (n.language || 'en').toUpperCase();
          const info = document.createElement('span');
          info.textContent = `${{n.action_count || 0}} actions • ${{String(n.created_at || '').slice(0, 10)}}`;
          meta.appendChild(lp);
          meta.appendChild(info);

          card.appendChild(t);
          card.appendChild(meta);
          frag.appendChild(card);
        }}
        listEl.replaceChildren(frag);
      }} catch (err) {{
        renderResultNotice(
          listEl,
          'Vault API unavailable. Start the studio via "python3 -m src.cli.main serve --port 8080".'
        );
      }}
    }}

    async function openVaultNote(noteId) {{
      try {{
        const resp = await fetch(`/api/notes/${{encodeURIComponent(noteId)}}`);
        if (!resp.ok) return;
        const data = await resp.json();
        isCustomActive = true;
        customSvg = data.svg || '';
        customMarkdown = data.mindmap_markdown || '';
        customTitle = data.title || noteId;
        const tmpl = (data.metadata && data.metadata.template) || 'client_meeting';
        currentTemplate = tmpl;
        document.getElementById('composer-title').value = data.title || '';
        document.getElementById('composer-lang').value = data.language || 'en';
        document.getElementById('composer-text').value = data.transcript || '';
        document.getElementById('composer-template').value = tmpl;
        document.querySelectorAll('#template-tabs .pill-btn').forEach(b => {{
          b.classList.toggle('active', b.getAttribute('onclick').includes(tmpl));
        }});
        updateTemplateIndicator();
        renderCurrentView();
        fitToScreen();
      }} catch (err) {{
        // ignore offline errors
      }}
    }}

    function switchTemplate(templateKey) {{
      if (isCustomActive && (document.getElementById('composer-text').value || '').trim()) {{
        synthesizeNote(templateKey);
        return;
      }}
      currentTemplate = templateKey;
      document.querySelectorAll('#template-tabs .pill-btn').forEach(b => {{
        b.classList.remove('active');
        if (b.getAttribute('onclick').includes(templateKey)) {{
          b.classList.add('active');
        }}
      }});
      updateTemplateIndicator();
      renderCurrentView();
    }}

    function switchScenario(scenarioKey) {{
      isCustomActive = false;
      currentScenario = scenarioKey;
      document.querySelectorAll('#scenario-tabs .pill-btn').forEach(b => {{
        b.classList.remove('active');
        if (b.getAttribute('onclick').includes(scenarioKey)) {{
          b.classList.add('active');
        }}
      }});
      
      // Auto-switch to recommended template for this scenario if user hasn't explicitly locked it
      if (DEFAULT_TEMPLATES[scenarioKey]) {{
        switchTemplate(DEFAULT_TEMPLATES[scenarioKey]);
      }} else {{
        renderCurrentView();
      }}
    }}

    function switchMode(mode) {{
      currentMode = mode;
      const bInfo = document.getElementById('btn-mode-infographic');
      const bTree = document.getElementById('btn-mode-tree');
      const infoView = document.getElementById('infographic-view');
      const treeView = document.getElementById('mindmap-tree-view');

      bInfo.classList.remove('active');
      bTree.classList.remove('active');

      if (mode === 'infographic') {{
        bInfo.classList.add('active');
        infoView.style.display = 'block';
        treeView.style.display = 'none';
      }} else {{
        bTree.classList.add('active');
        infoView.style.display = 'none';
        treeView.style.display = 'block';
        renderD3Tree(getCurrentMarkdown());
      }}
      renderCurrentView();
    }}

    function getCurrentMarkdown() {{
      if (isCustomActive && customMarkdown) {{
        return customMarkdown;
      }}
      return MARKDOWNS[currentScenario] || '';
    }}

    function updateTemplateIndicator() {{
      const meta = TEMPLATE_META[currentTemplate] || {{ name: currentTemplate, dotColor: "#2563eb", desc: "" }};
      document.getElementById('template-dot').style.background = meta.dotColor;
      const descEl = document.getElementById('template-desc');
      const strong = document.createElement('strong');
      strong.textContent = meta.name;
      const span = document.createElement('span');
      span.style.color = '#64748b';
      span.textContent = isCustomActive ? `Custom: ${{customTitle}}` : meta.desc;
      descEl.replaceChildren(
        document.createTextNode('Template: '),
        strong,
        document.createTextNode(' • '),
        span
      );
    }}

    function getCurrentSVG() {{
      if (isCustomActive && customSvg) {{
        return customSvg;
      }}
      if (TEMPLATE_SVGS[currentScenario] && TEMPLATE_SVGS[currentScenario][currentTemplate]) {{
        return TEMPLATE_SVGS[currentScenario][currentTemplate];
      }}
      // Fallback
      return TEMPLATE_SVGS['hu_phone_call']['client_meeting'];
    }}

    function renderCurrentView() {{
      if (currentMode === 'infographic') {{
        const stage = document.getElementById('canvas-stage');
        const doc = new DOMParser().parseFromString(getCurrentSVG(), 'image/svg+xml');
        const svgEl = doc.documentElement;
        if (svgEl && svgEl.tagName.toLowerCase() === 'svg' && !doc.querySelector('parsererror')) {{
          stage.replaceChildren(document.importNode(svgEl, true));
        }}
      }} else {{
        renderD3Tree(getCurrentMarkdown());
      }}
    }}

    /* Pan & Zoom Mechanics */
    function applyTransform() {{
      const stage = document.getElementById('canvas-stage');
      stage.style.transform = `translate(${{panX}}px, ${{panY}}px) scale(${{zoomLevel}})`;
      document.getElementById('zoom-text').textContent = `${{Math.round(zoomLevel * 100)}}%`;
    }}

    function zoomStep(delta) {{
      zoomLevel = Math.max(0.4, Math.min(2.5, zoomLevel + delta));
      applyTransform();
    }}

    function fitToScreen() {{
      const container = document.getElementById('infographic-view');
      const cw = container.clientWidth || 1280;
      const ch = container.clientHeight || 800;
      const scaleW = (cw - 64) / 1280;
      const scaleH = (ch - 64) / 800;
      zoomLevel = Math.min(1.0, Math.min(scaleW, scaleH));
      panX = 0;
      panY = 0;
      applyTransform();
    }}

    function resetZoomAndPan() {{
      fitToScreen();
    }}

    function setupPanAndZoom() {{
      const container = document.getElementById('infographic-view');

      container.addEventListener('wheel', (e) => {{
        e.preventDefault();
        const delta = e.deltaY < 0 ? 0.08 : -0.08;
        zoomLevel = Math.max(0.4, Math.min(2.5, zoomLevel + delta));
        applyTransform();
      }}, {{ passive: false }});

      container.addEventListener('mousedown', (e) => {{
        // Only drag with primary mouse button and not on controls
        if (e.button !== 0 || e.target.closest('.floating-zoom-bar')) return;
        isDragging = true;
        startX = e.clientX - panX;
        startY = e.clientY - panY;
      }});

      window.addEventListener('mousemove', (e) => {{
        if (!isDragging) return;
        panX = e.clientX - startX;
        panY = e.clientY - startY;
        applyTransform();
      }});

      window.addEventListener('mouseup', () => {{
        isDragging = false;
      }});
    }}

    /* Export Functions */
    function downloadPNG() {{
      const svgData = getCurrentSVG();
      const svgBlob = new Blob([svgData], {{ type: 'image/svg+xml;charset=utf-8' }});
      const url = URL.createObjectURL(svgBlob);
      const img = new Image();
      img.onload = function() {{
        const canvas = document.createElement('canvas');
        canvas.width = 2560; // 2x Crisp Retina
        canvas.height = 1600;
        const ctx = canvas.getContext('2d');
        ctx.fillStyle = '#f8fafc';
        ctx.fillRect(0, 0, canvas.width, canvas.height);
        ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
        URL.revokeObjectURL(url);
        
        const pngUrl = canvas.toDataURL('image/png');
        const link = document.createElement('a');
        link.download = `infographic_${{currentScenario}}_${{currentTemplate}}.png`;
        link.href = pngUrl;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
      }};
      img.src = url;
    }}

    function downloadSVG() {{
      const svgData = getCurrentSVG();
      const blob = new Blob([svgData], {{ type: 'image/svg+xml;charset=utf-8' }});
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `infographic_${{currentScenario}}_${{currentTemplate}}.svg`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      URL.revokeObjectURL(url);
    }}

    function copySVG() {{
      const svgData = getCurrentSVG();
      navigator.clipboard.writeText(svgData).then(() => {{
        const toast = document.getElementById('toast');
        toast.classList.add('show');
        setTimeout(() => toast.classList.remove('show'), 2000);
      }});
    }}

    /* D3 Mind Map Tree View */
    function parseMarkdownToTree(mdText) {{
      const lines = mdText.split('\\n').filter(l => l.trim().length > 0);
      const root = {{ name: "VoxVault Core", children: [] }};
      const stack = [root];

      for (const line of lines) {{
        const match = line.match(/^(\\s*)(?:-|\\*|\\d+\\.)\\s+(.+)$/);
        if (!match) continue;

        const indent = match[1].length;
        const name = match[2].replace(/\\*\\*/g, '').trim();
        const level = Math.floor(indent / 2) + 1;
        const node = {{ name, children: [] }};

        while (stack.length > level) {{
          stack.pop();
        }}

        const parent = stack[stack.length - 1];
        if (!parent.children) parent.children = [];
        parent.children.push(node);
        stack.push(node);
      }}

      return root;
    }}

    function renderD3Tree(mdText) {{
      const treeData = parseMarkdownToTree(mdText);
      const svg = document.getElementById("d3-svg");
      while (svg.firstChild) svg.removeChild(svg.firstChild);

      const ns = "http://www.w3.org/2000/svg";
      const container = document.getElementById("mindmap-tree-view");
      const height = (container && container.clientHeight) || 800;

      const g = document.createElementNS(ns, "g");
      svg.appendChild(g);

      // Compute horizontal tree layout (recursive leaf Y-stacking, parent centered)
      const nodeStepY = 48;
      const levelStepX = 220;
      let nextLeafY = 0;
      const nodes = [];
      const links = [];

      function layout(node, depth) {{
        node.depth = depth;
        node.x = depth * levelStepX;
        const children = node.children || [];
        if (children.length === 0) {{
          node.y = nextLeafY;
          nextLeafY += nodeStepY;
        }} else {{
          for (const child of children) {{
            layout(child, depth + 1);
            links.push({{ source: node, target: child }});
          }}
          node.y = (children[0].y + children[children.length - 1].y) / 2;
        }}
        nodes.push(node);
      }}

      layout(treeData, 0);

      // Center vertically around y=0
      const yOffset = treeData.y || 0;
      for (const n of nodes) n.y -= yOffset;

      const palette = ["#2563eb", "#f43f5e", "#0284c7", "#d97706", "#16a34a"];
      const colorFor = (d) => palette[d % palette.length];

      // Links (horizontal cubic Bezier)
      for (const l of links) {{
        const path = document.createElementNS(ns, "path");
        const midX = (l.source.x + l.target.x) / 2;
        path.setAttribute("class", "tree-link");
        path.setAttribute(
          "d",
          `M${{l.source.x}},${{l.source.y}} C${{midX}},${{l.source.y}} ${{midX}},${{l.target.y}} ${{l.target.x}},${{l.target.y}}`
        );
        path.setAttribute("stroke", colorFor(l.target.depth));
        path.setAttribute("stroke-width", String(Math.max(1.8, 3.5 - l.target.depth * 0.6)));
        path.setAttribute("stroke-opacity", "0.7");
        g.appendChild(path);
      }}

      // Nodes
      for (const d of nodes) {{
        const ng = document.createElementNS(ns, "g");
        ng.setAttribute("class", "tree-node");
        ng.setAttribute("transform", `translate(${{d.x}},${{d.y}})`);

        const rect = document.createElementNS(ns, "rect");
        rect.setAttribute("rx", "8");
        rect.setAttribute("ry", "8");
        rect.setAttribute("y", "-14");
        rect.setAttribute("x", "-6");
        rect.setAttribute("height", "28");
        rect.setAttribute("width", String(Math.min(240, d.name.length * 8 + 24)));
        rect.setAttribute("fill", d.depth === 0 ? "#eff6ff" : "#ffffff");
        rect.setAttribute("stroke", colorFor(d.depth));
        rect.setAttribute("stroke-width", d.depth === 0 ? "2" : "1.2");
        ng.appendChild(rect);

        const text = document.createElementNS(ns, "text");
        text.setAttribute("x", "6");
        text.setAttribute("y", "4");
        text.setAttribute("fill", "#0f172a");
        text.setAttribute("font-size", d.depth === 0 ? "13px" : "11.5px");
        text.setAttribute("font-weight", d.depth === 0 ? "800" : "600");
        text.textContent = d.name.length > 28 ? d.name.substring(0, 26) + "…" : d.name;
        ng.appendChild(text);

        g.appendChild(ng);
      }}

      // Pan & wheel zoom
      let tx = 140;
      let ty = height / 2;
      let scale = 0.85;
      const applyTransform = () => {{
        g.setAttribute("transform", `translate(${{tx}},${{ty}}) scale(${{scale}})`);
      }};
      applyTransform();

      let dragging = false;
      let startX = 0;
      let startY = 0;
      svg.onpointerdown = (e) => {{
        dragging = true;
        startX = e.clientX - tx;
        startY = e.clientY - ty;
        svg.setPointerCapture(e.pointerId);
      }};
      svg.onpointermove = (e) => {{
        if (!dragging) return;
        tx = e.clientX - startX;
        ty = e.clientY - startY;
        applyTransform();
      }};
      svg.onpointerup = () => {{ dragging = false; }};
      svg.onpointercancel = () => {{ dragging = false; }};
      svg.onwheel = (e) => {{
        e.preventDefault();
        const factor = e.deltaY < 0 ? 1.1 : 0.9;
        const nextScale = Math.min(2.5, Math.max(0.3, scale * factor));
        const rect = svg.getBoundingClientRect();
        const mx = e.clientX - rect.left;
        const my = e.clientY - rect.top;
        tx = mx - (mx - tx) * (nextScale / scale);
        ty = my - (my - ty) * (nextScale / scale);
        scale = nextScale;
        applyTransform();
      }};
    }}

    window.onload = init;
  </script>
</body>
</html>
"""
    with open(index_path, "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"Successfully generated updated web studio at {index_path} ({len(html_content)} bytes)")


if __name__ == "__main__":
    build_studio()
