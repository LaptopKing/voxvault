# -*- coding: utf-8 -*-
"""
Lively, Bright & Nice Executive Infographic Hybrid Engine for Cephalo Note Taking.
Transforms structured conversation JSON into a clean, human-first, high-clarity 1280x800 SVG poster
with crisp light typography, soft pastel topic islands, and organic semantic flow conduits.
"""

import html
import json
import os
import shutil
import subprocess
import tempfile
from typing import Any
try:
    from src.visual.scenarios import SCENARIO_DATA
except ImportError:
    from .scenarios import SCENARIO_DATA

def _esc(val: Any) -> str:
    return html.escape(str(val), quote=True)


class BrightInfographicEngine:
    @staticmethod
    def render_template(template_name: str, data_or_key: Any) -> str:
        """Renders an infographic SVG using the specialized template system."""
        from src.visual.templates import TemplateEngine
        if isinstance(data_or_key, str):
            data = SCENARIO_DATA.get(data_or_key, SCENARIO_DATA.get("hu_phone_call", {}))
        else:
            data = data_or_key
        return TemplateEngine.render(template_name, data)

    @staticmethod
    def render_bright_scenario_svg(scenario_key: str) -> str:
        data = SCENARIO_DATA.get(scenario_key, SCENARIO_DATA["hu_phone_call"])
        width = 1280
        height = 800
        
        svg = []
        svg.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" style="background:#f8fafc; font-family:-apple-system, BlinkMacSystemFont, \'Inter\', \'Segoe UI\', Roboto, sans-serif;">')
        
        # Defs
        svg.append("""  <defs>
    <!-- Soft Warm Light Gradients -->
    <radialGradient id="canvasGlow" cx="20%" cy="15%" r="85%">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="60%" stop-color="#f8fafc"/>
      <stop offset="100%" stop-color="#f1f5f9"/>
    </radialGradient>
    
    <linearGradient id="heroBarGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#3b82f6"/>
      <stop offset="100%" stop-color="#6366f1"/>
    </linearGradient>

    <linearGradient id="coralBarGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#f43f5e"/>
      <stop offset="100%" stop-color="#fb7185"/>
    </linearGradient>

    <linearGradient id="cyanBarGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#0284c7"/>
      <stop offset="100%" stop-color="#38bdf8"/>
    </linearGradient>

    <linearGradient id="amberBarGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#d97706"/>
      <stop offset="100%" stop-color="#fbbf24"/>
    </linearGradient>

    <!-- Clean Elevation Shadows -->
    <filter id="softCardShadow" x="-8%" y="-6%" width="116%" height="116%">
      <feDropShadow dx="0" dy="6" stdDeviation="10" flood-color="#0f172a" flood-opacity="0.05"/>
      <feDropShadow dx="0" dy="1" stdDeviation="2" flood-color="#0f172a" flood-opacity="0.04"/>
    </filter>

    <filter id="badgeShadow" x="-10%" y="-10%" width="120%" height="120%">
      <feDropShadow dx="0" dy="2" stdDeviation="3" flood-color="#0f172a" flood-opacity="0.06"/>
    </filter>

    <!-- Marker Arrowheads -->
    <marker id="arrowCoral" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto">
      <path d="M 0 1 L 7 4 L 0 7 z" fill="#f43f5e"/>
    </marker>
    <marker id="arrowCyan" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto">
      <path d="M 0 1 L 7 4 L 0 7 z" fill="#0284c7"/>
    </marker>
    <marker id="arrowAmber" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto">
      <path d="M 0 1 L 7 4 L 0 7 z" fill="#d97706"/>
    </marker>

    <!-- Subtle Dot Matrix -->
    <pattern id="lightGridDots" width="24" height="24" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="0.9" fill="#cbd5e1" opacity="0.6"/>
    </pattern>
  </defs>""")
        
        # Base canvas
        svg.append('  <rect width="1280" height="800" fill="url(#canvasGlow)"/>')
        svg.append('  <rect width="1280" height="800" fill="url(#lightGridDots)"/>')
        
        # Ambient Warm Accents
        svg.append('  <circle cx="180" cy="180" r="160" fill="#dbeafe" opacity="0.4" filter="blur(70px)"/>')
        svg.append('  <circle cx="680" cy="200" r="150" fill="#ffe4e6" opacity="0.45" filter="blur(70px)"/>')
        svg.append('  <circle cx="680" cy="560" r="150" fill="#e0f2fe" opacity="0.45" filter="blur(70px)"/>')
        svg.append('  <circle cx="1090" cy="380" r="170" fill="#fef3c7" opacity="0.45" filter="blur(70px)"/>')
        
        # 1. Top Header Bar
        cat = _esc(data.get("category", "BESZÉLGETÉS SZINTÉZIS"))
        dur = _esc(data.get("duration", "04:12"))
        date_str = _esc(data.get("date", "2026. nov. 9."))
        svg.append(f"""  <!-- TOP HEADER -->
  <g transform="translate(48, 26)">
    <rect x="0" y="0" width="236" height="28" rx="8" fill="#eff6ff" stroke="#bfdbfe" stroke-width="1"/>
    <text x="14" y="19" font-size="11.5" font-weight="800" fill="#1d4ed8" letter-spacing="0.4">📞 {cat}</text>
    <text x="252" y="19" font-size="12.5" font-weight="600" fill="#64748b">Időtartam: <tspan font-weight="700" fill="#334155">{dur}</tspan> • Dátum: <tspan font-weight="700" fill="#334155">{date_str}</tspan> • Vault: <tspan font-weight="700" fill="#0284c7">Cephalo On-Device</tspan></text>
    <rect x="1004" y="0" width="186" height="28" rx="8" fill="#f1f5f9" stroke="#cbd5e1" stroke-width="1"/>
    <text x="1097" y="18" font-size="11" font-weight="800" fill="#475569" text-anchor="middle" letter-spacing="0.5">EXECUTIVE SYNTHESIS</text>
  </g>""")
        
        # 2. Conduits (Behind islands)
        cond = data.get("conduits", {})
        c_req = _esc(cond.get("req", "KÖVETELMÉNY"))
        c_arch = _esc(cond.get("arch", "ARCHITEKTÚRA"))
        c_enf = _esc(cond.get("enforce", "KÉNYSZERÍTI: OFFLINE"))
        c_del = _esc(cond.get("deliver", "SZÁLLÍTJA ➔"))
        
        svg.append(f"""  <!-- RELATIONAL CONDUITS (MIND MAP FLOW) -->
  <path d="M 400 230 C 426 230, 426 195, 452 195" fill="none" stroke="#f43f5e" stroke-width="2.5" stroke-dasharray="5,4" marker-end="url(#arrowCoral)"/>
  <g transform="translate(408, 190)" filter="url(#badgeShadow)">
    <rect x="-8" y="-9" width="104" height="20" rx="10" fill="#ffffff" stroke="#fecdd3" stroke-width="1.5"/>
    <text x="44" y="5" font-size="9" font-weight="800" fill="#e11d48" text-anchor="middle">{c_req}</text>
  </g>

  <path d="M 400 520 C 426 520, 426 540, 452 540" fill="none" stroke="#0284c7" stroke-width="2.5" stroke-dasharray="5,4" marker-end="url(#arrowCyan)"/>
  <g transform="translate(408, 532)" filter="url(#badgeShadow)">
    <rect x="-8" y="-9" width="104" height="20" rx="10" fill="#ffffff" stroke="#bae6fd" stroke-width="1.5"/>
    <text x="44" y="5" font-size="9" font-weight="800" fill="#0369a1" text-anchor="middle">{c_arch}</text>
  </g>

  <path d="M 672 384 L 672 414" fill="none" stroke="#e11d48" stroke-width="2" marker-end="url(#arrowCyan)"/>
  <g transform="translate(672, 399)" filter="url(#badgeShadow)">
    <rect x="-70" y="-9" width="140" height="20" rx="10" fill="#ffffff" stroke="#fecdd3" stroke-width="1.5"/>
    <text x="0" y="5" font-size="9" font-weight="800" fill="#be123c" text-anchor="middle">{c_enf}</text>
  </g>

  <path d="M 882 540 C 908 540, 900 440, 924 440" fill="none" stroke="#d97706" stroke-width="2.5" stroke-dasharray="5,4" marker-end="url(#arrowAmber)"/>
  <g transform="translate(886, 480)" filter="url(#badgeShadow)">
    <rect x="-8" y="-9" width="88" height="20" rx="10" fill="#ffffff" stroke="#fde68a" stroke-width="1.5"/>
    <text x="36" y="5" font-size="9.5" font-weight="800" fill="#b45309" text-anchor="middle">{c_del}</text>
  </g>""")
        
        # 3. Hero Anchor Island (Left, w=354, h=668)
        title = _esc(data.get("title", ""))
        subtitle = _esc(data.get("subtitle", ""))
        desc_lines = [_esc(x) for x in data.get("desc_lines", [])]
        
        svg.append(f"""  <!-- HERO ANCHOR ISLAND -->
  <g transform="translate(48, 70)" filter="url(#softCardShadow)">
    <rect width="354" height="668" rx="20" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.5"/>
    <path d="M 0 20 Q 0 0 20 0 L 334 0 Q 354 0 354 20 L 354 8 L 0 8 Z" fill="url(#heroBarGrad)"/>

    <!-- Header Badge -->
    <g transform="translate(24, 24)">
      <rect width="134" height="24" rx="6" fill="#eff6ff"/>
      <circle cx="12" cy="12" r="5" fill="#3b82f6"/>
      <text x="24" y="16" font-size="10.5" font-weight="800" fill="#1d4ed8" letter-spacing="0.6">KÖZPONTI FÓKUSZ</text>
      
      <text x="0" y="52" font-size="20" font-weight="900" fill="#0f172a" letter-spacing="-0.4">{title}</text>
      <text x="0" y="74" font-size="13" font-weight="700" fill="#2563eb">{subtitle}</text>
      <text x="0" y="96" font-size="11.5" font-weight="500" fill="#64748b">{desc_lines[0] if len(desc_lines) > 0 else ''}</text>
      <text x="0" y="112" font-size="11.5" font-weight="500" fill="#64748b">{desc_lines[1] if len(desc_lines) > 1 else ''}</text>
    </g>""")
        
        # Participants
        parts = data.get("participants", [])
        svg.append("""    <!-- Participants Block -->
    <g transform="translate(24, 168)">
      <text x="0" y="10" font-size="10" font-weight="800" fill="#94a3b8" letter-spacing="0.8">ÉRINTETT SZEREPLŐK / MÓDOK</text>""")
        
        y_off = 22
        for p in parts[:2]:
            p_name = _esc(p.get("name", ""))
            p_note = _esc(p.get("note", ""))
            p_av = _esc(p.get("avatar", "P"))
            p_col = _esc(p.get("color", "#3b82f6"))
            svg.append(f"""      <g transform="translate(0, {y_off})">
        <rect width="306" height="56" rx="12" fill="#f8fafc" stroke="#e2e8f0" stroke-width="1"/>
        <circle cx="28" cy="28" r="16" fill="{p_col}"/>
        <text x="28" y="33" font-size="13" font-weight="900" fill="#ffffff" text-anchor="middle">{p_av}</text>
        <text x="54" y="23" font-size="12.5" font-weight="800" fill="#0f172a">{p_name}</text>
        <text x="54" y="41" font-size="11" font-weight="600" fill="#2563eb">{p_note}</text>
      </g>""")
            y_off += 66
        svg.append("    </g>")
        
        # Thesis Card
        thesis = data.get("thesis", {})
        t_tag = _esc(thesis.get("tag", "FŐ TÉZIS"))
        t_title = _esc(thesis.get("title", ""))
        t_lines = [_esc(x) for x in thesis.get("body_lines", [])]
        t_concl = _esc(thesis.get("conclusion", ""))
        svg.append(f"""    <!-- Core Thesis Card -->
    <g transform="translate(24, 342)">
      <rect width="306" height="142" rx="14" fill="#eff6ff" stroke="#bfdbfe" stroke-width="1.5"/>
      <rect x="14" y="14" width="76" height="20" rx="4" fill="#dbeafe"/>
      <text x="52" y="28" font-size="9.5" font-weight="800" fill="#1d4ed8" text-anchor="middle">{t_tag}</text>
      <text x="14" y="56" font-size="14.5" font-weight="900" fill="#0f172a">{t_title}</text>
      <text x="14" y="78" font-size="11.5" font-weight="500" fill="#334155">{t_lines[0] if len(t_lines)>0 else ''}</text>
      <text x="14" y="96" font-size="11.5" font-weight="500" fill="#334155">{t_lines[1] if len(t_lines)>1 else ''}</text>
      <text x="14" y="114" font-size="11.5" font-weight="500" fill="#334155">{t_lines[2] if len(t_lines)>2 else ''}</text>
      <text x="14" y="132" font-size="11.5" font-weight="800" fill="#0284c7">{t_concl}</text>
    </g>""")
        
        # Metrics
        metrics = data.get("metrics", [])
        svg.append("""    <!-- Spark Metrics -->
    <g transform="translate(24, 506)">
      <text x="0" y="10" font-size="10" font-weight="800" fill="#94a3b8" letter-spacing="0.8">FŐBB PARAMÉTEREK</text>""")
        x_m = 0
        for m in metrics[:3]:
            m_val = _esc(m.get("val", ""))
            m_lbl = _esc(m.get("label", ""))
            m_col = _esc(m.get("color", "#2563eb"))
            # Map dark colors to vibrant readable light colors if needed
            if m_col == "#38bdf8": m_col = "#0284c7"
            if m_col == "#34d399": m_col = "#059669"
            if m_col == "#fbbf24": m_col = "#d97706"
            svg.append(f"""      <g transform="translate({x_m}, 22)">
        <rect width="96" height="54" rx="10" fill="#f8fafc" stroke="#e2e8f0" stroke-width="1"/>
        <text x="48" y="26" font-size="16" font-weight="900" fill="{m_col}" text-anchor="middle">{m_val}</text>
        <text x="48" y="42" font-size="9" font-weight="800" fill="#64748b" text-anchor="middle">{m_lbl}</text>
      </g>""")
            x_m += 105
        svg.append("    </g>")
        
        # Vault status
        v_tag = _esc(data.get("vault_tag", "#offline-vault"))
        svg.append(f"""    <!-- Vault Footer Chip -->
    <g transform="translate(24, 608)">
      <rect width="306" height="38" rx="8" fill="#f0fdf4" stroke="#bbf7d0" stroke-width="1"/>
      <circle cx="20" cy="19" r="5" fill="#16a34a"/>
      <text x="34" y="23" font-size="11" font-weight="700" fill="#15803d">Cephalo Memóriába rögzítve</text>
      <text x="292" y="23" font-size="11" font-weight="800" fill="#0284c7" text-anchor="end">{v_tag}</text>
    </g>
  </g>""")
        
        # 4. Island 1: Constraint Island (Coral, x=452, y=70, w=430, h=314)
        constr = data.get("constraints", {})
        c_title = _esc(constr.get("title", "KORLÁTOZÁSOK"))
        c_badge = _esc(constr.get("badge", "SZIGORÚ"))
        c_cards = constr.get("cards", [])
        
        svg.append(f"""  <!-- CONSTRAINT ISLAND (CORAL / ROSE) -->
  <g transform="translate(452, 70)" filter="url(#softCardShadow)">
    <rect width="430" height="314" rx="20" fill="#ffffff" stroke="#fecdd3" stroke-width="1.5"/>
    <path d="M 0 20 Q 0 0 20 0 L 410 0 Q 430 0 430 20 L 430 8 L 0 8 Z" fill="url(#coralBarGrad)"/>

    <g transform="translate(24, 20)">
      <circle cx="14" cy="14" r="14" fill="#ffe4e6"/>
      <text x="14" y="19" font-size="14" font-weight="900" text-anchor="middle">🛑</text>
      <text x="38" y="19" font-size="13.5" font-weight="900" fill="#9f1239" letter-spacing="0.4">{c_title}</text>
      <rect x="312" y="3" width="70" height="22" rx="6" fill="#ffe4e6"/>
      <text x="347" y="17" font-size="10" font-weight="800" fill="#be123c" text-anchor="middle">{c_badge}</text>
    </g>""")
        
        y_card = 60
        for card in c_cards[:2]:
            icon = _esc(card.get("icon", "🚫"))
            ctit = _esc(card.get("title", ""))
            cpill = _esc(card.get("pill", ""))
            csub = _esc(card.get("sub", ""))
            cdets = [_esc(x) for x in card.get("details", [])]
            svg.append(f"""    <g transform="translate(20, {y_card})">
      <rect width="390" height="110" rx="12" fill="#fff1f2" stroke="#fecdd3" stroke-width="1"/>
      <rect x="14" y="14" width="30" height="30" rx="8" fill="#ffe4e6"/>
      <text x="29" y="34" font-size="15" font-weight="900" text-anchor="middle">{icon}</text>
      <text x="54" y="27" font-size="13.5" font-weight="800" fill="#0f172a">{ctit}</text>
      <rect x="256" y="14" width="120" height="20" rx="6" fill="#fecdd3"/>
      <text x="316" y="27" font-size="9" font-weight="800" fill="#9f1239" text-anchor="middle">{cpill}</text>
      <text x="54" y="47" font-size="11.5" font-weight="700" fill="#be123c">{csub}</text>
      <text x="54" y="66" font-size="11.5" font-weight="500" fill="#475569">{cdets[0] if len(cdets)>0 else ''}</text>
      <text x="54" y="84" font-size="11.5" font-weight="500" fill="#475569">{cdets[1] if len(cdets)>1 else ''}</text>
    </g>""")
            y_card += 124
        svg.append("  </g>")
        
        # 5. Island 2: Pipeline Engine (Sky Blue / Teal, x=452, y=414, w=430, h=324)
        pipe = data.get("pipeline", {})
        p_title = _esc(pipe.get("title", "FELDOLGOZÁSI MOTOR"))
        p_badge = _esc(pipe.get("badge", "FLOW"))
        p_steps = pipe.get("steps", [])
        
        svg.append(f"""  <!-- ARCHITECTURE ENGINE ISLAND (SKY BLUE / TEAL) -->
  <g transform="translate(452, 414)" filter="url(#softCardShadow)">
    <rect width="430" height="324" rx="20" fill="#ffffff" stroke="#bae6fd" stroke-width="1.5"/>
    <path d="M 0 20 Q 0 0 20 0 L 410 0 Q 430 0 430 20 L 430 8 L 0 8 Z" fill="url(#cyanBarGrad)"/>

    <g transform="translate(24, 20)">
      <circle cx="14" cy="14" r="14" fill="#e0f2fe"/>
      <text x="14" y="19" font-size="14" font-weight="900" text-anchor="middle">⚡</text>
      <text x="38" y="19" font-size="13.5" font-weight="900" fill="#0369a1" letter-spacing="0.4">{p_title}</text>
      <rect x="292" y="3" width="90" height="22" rx="6" fill="#e0f2fe"/>
      <text x="337" y="17" font-size="10" font-weight="800" fill="#0284c7" text-anchor="middle">{p_badge}</text>
    </g>""")
        
        y_step = 54
        for s in p_steps[:4]:
            num = _esc(s.get("num", "1"))
            stit = _esc(s.get("title", ""))
            sdesc = _esc(s.get("desc", ""))
            is_final = s.get("is_final", False)
            
            card_bg = "#ecfdf5" if is_final else "#f0f9ff"
            card_stroke = "#a7f3d0" if is_final else "#bae6fd"
            c_fill = "#16a34a" if is_final else "#0284c7"
            tit_col = "#15803d" if is_final else "#0f172a"
            desc_col = "#166534" if is_final else "#475569"
            
            svg.append(f"""    <g transform="translate(20, {y_step})">
      <rect width="390" height="54" rx="10" fill="{card_bg}" stroke="{card_stroke}" stroke-width="{'1.5' if is_final else '1'}"/>
      <circle cx="26" cy="27" r="13" fill="{c_fill}"/>
      <text x="26" y="32" font-size="11.5" font-weight="900" fill="#ffffff" text-anchor="middle">{num}</text>
      <text x="48" y="22" font-size="12.5" font-weight="800" fill="{tit_col}">{stit}</text>
      <text x="48" y="40" font-size="11" font-weight="500" fill="{desc_col}">{sdesc}</text>
    </g>""")
            if y_step < 220:
                svg.append(f'    <path d="M 215 {y_step+54} L 215 {y_step+64}" stroke="#0284c7" stroke-width="2" stroke-dasharray="2,2"/>')
            y_step += 64
        svg.append("  </g>")
        
        # 6. Island 3: Roadmap (Amber, x=912, y=70, w=320, h=668)
        road = data.get("roadmap", {})
        r_title = _esc(road.get("title", "FELELŐSÖK & HATÁRIDŐK"))
        r_sec = _esc(road.get("section", "ÜTEMTERV"))
        r_items = road.get("items", [])
        r_foot = _esc(road.get("footer_badge", "Jóváhagyva ✓"))
        
        svg.append(f"""  <!-- ROADMAP ISLAND (AMBER / GOLD) -->
  <g transform="translate(912, 70)" filter="url(#softCardShadow)">
    <rect width="320" height="668" rx="20" fill="#ffffff" stroke="#fde68a" stroke-width="1.5"/>
    <path d="M 0 20 Q 0 0 20 0 L 300 0 Q 320 0 320 20 L 320 8 L 0 8 Z" fill="url(#amberBarGrad)"/>

    <g transform="translate(20, 20)">
      <circle cx="14" cy="14" r="14" fill="#fef3c7"/>
      <text x="14" y="19" font-size="14" font-weight="900" text-anchor="middle">🎯</text>
      <text x="38" y="19" font-size="13" font-weight="900" fill="#92400e" letter-spacing="0.4">{r_title}</text>
    </g>

    <g transform="translate(20, 62)">
      <text x="0" y="10" font-size="10" font-weight="800" fill="#b45309" letter-spacing="0.8">{r_sec}</text>
    </g>""")
        
        y_task = 84
        for it in r_items[:3]:
            owner = _esc(it.get("owner", ""))
            av = _esc(it.get("avatar", "P"))
            av_bg = _esc(it.get("avatar_bg", "#0284c7"))
            pill = _esc(it.get("pill", ""))
            it_tit = _esc(it.get("title", ""))
            it_lines = [_esc(x) for x in it.get("desc_lines", [])]
            dl = _esc(it.get("deadline", ""))
            acc_bar = it.get("accent_bar", "#0284c7")
            
            # Bright colors for tasks
            card_fill = "#fffbeb"
            card_stroke = "#fef3c7"
            pill_bg = "#fef3c7"
            pill_text = "#b45309"
            
            if pill in ["KRITIKUS", "CRITICAL"]:
                acc_bar = "#e11d48"
                av_bg = "#e11d48"
                pill_bg = "#ffe4e6"
                pill_text = "#be123c"
            elif pill in ["DÖNTÉS", "FINAL", "PILOT"]:
                acc_bar = "#16a34a"
                av_bg = "#16a34a"
                pill_bg = "#dcfce7"
                pill_text = "#15803d"
            else:
                acc_bar = "#0284c7"
                av_bg = "#0284c7"
                pill_bg = "#e0f2fe"
                pill_text = "#0369a1"

            svg.append(f"""    <g transform="translate(18, {y_task})">
      <rect width="284" height="154" rx="12" fill="{card_fill}" stroke="{card_stroke}" stroke-width="1.5"/>
      <rect width="5" height="154" rx="2" fill="{acc_bar}"/>
      
      <g transform="translate(16, 16)">
        <circle cx="10" cy="10" r="11" fill="{av_bg}"/>
        <text x="10" y="15" font-size="10" font-weight="900" fill="#ffffff" text-anchor="middle">{av}</text>
        <text x="28" y="14" font-size="11.5" font-weight="800" fill="#0f172a">{owner}</text>
      </g>
      
      <rect x="194" y="13" width="76" height="20" rx="6" fill="{pill_bg}"/>
      <text x="232" y="27" font-size="9" font-weight="800" fill="{pill_text}" text-anchor="middle">{pill}</text>
      
      <text x="16" y="58" font-size="13" font-weight="800" fill="#0f172a">{it_tit}</text>
      <text x="16" y="78" font-size="11.5" font-weight="500" fill="#475569">{it_lines[0] if len(it_lines)>0 else ''}</text>
      <text x="16" y="94" font-size="11.5" font-weight="500" fill="#475569">{it_lines[1] if len(it_lines)>1 else ''}</text>
      
      <g transform="translate(16, 112)">
        <rect width="252" height="28" rx="6" fill="#ffffff" stroke="#fde68a" stroke-width="1"/>
        <text x="12" y="18" font-size="11" font-weight="800" fill="#b45309">{dl}</text>
      </g>
    </g>""")
            if y_task < 400:
                svg.append(f'    <path d="M 160 {y_task+154} L 160 {y_task+172}" stroke="#d97706" stroke-width="2" stroke-dasharray="3,3"/>')
            y_task += 172
            
        svg.append(f"""    <g transform="translate(18, 604)">
      <rect width="284" height="42" rx="8" fill="#f0fdf4" stroke="#bbf7d0" stroke-width="1"/>
      <circle cx="18" cy="21" r="5" fill="#16a34a"/>
      <text x="32" y="25" font-size="11.5" font-weight="800" fill="#15803d">{r_foot}</text>
    </g>
  </g>""")
        
        # 7. Footer
        svg.append("""  <!-- FOOTER -->
  <g transform="translate(48, 756)">
    <text x="0" y="16" font-size="11" font-weight="600" fill="#64748b">🔒 100% On-Device Vault • Verified Privacy • Vector-Indexed for Cephalo RAG</text>
    <text x="1184" y="16" font-size="11" font-weight="800" fill="#94a3b8" text-anchor="end">CEPHALO EXECUTIVE VISUAL SYNTHESIS</text>
  </g>
</svg>""")
        return "\n".join(svg)

def export_bright_scenarios(output_dir: str):
    os.makedirs(output_dir, exist_ok=True)
    for key in SCENARIO_DATA:
        svg_content = BrightInfographicEngine.render_bright_scenario_svg(key)
        svg_path = os.path.join(output_dir, f"bright_infographic_{key}.svg")
        with open(svg_path, "w", encoding="utf-8") as f:
            f.write(svg_content)
        print(f"Generated Bright SVG: {svg_path}")
        
        # Render PNG via Firefox headless (if available)
        firefox_bin = shutil.which("firefox") or "/usr/sbin/firefox"
        if not os.path.exists(firefox_bin):
            print(f"[BrightInfographicEngine] Warning: Firefox not found at {firefox_bin}, skipping PNG render.")
            continue

        html_wrapper = f"<!DOCTYPE html><html><body style='margin:0; background:#f8fafc;'>{svg_content}</body></html>"
        png_path = os.path.abspath(os.path.join(output_dir, f"bright_infographic_{key}.png"))

        with tempfile.TemporaryDirectory(prefix="voxvault_fx_") as tmp_dir:
            fx_profile_dir = os.path.join(tmp_dir, "profile")
            os.makedirs(fx_profile_dir, exist_ok=True)
            html_path = os.path.join(tmp_dir, f"render_bright_{key}.html")
            with open(html_path, "w", encoding="utf-8") as f:
                f.write(html_wrapper)

            cmd = [
                firefox_bin,
                "--headless",
                "--window-size", "1280,800",
                "--profile", fx_profile_dir,
                "--screenshot", png_path,
                f"file://{html_path}"
            ]
            try:
                subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=15)
                print(f"Rendered Bright PNG: {png_path}")
            except Exception as e:
                print(f"Failed to render PNG for {key}: {e}")

if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "..", "output", "visual")
    export_bright_scenarios(out)
