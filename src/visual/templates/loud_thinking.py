# -*- coding: utf-8 -*-
"""
Solo Loud Thinking & Reflection Specialized Infographic Template.
Focuses on:
- Prominent 35-40% Hero Hub featuring the central epiphany & core thesis.
- Cognitive forks and architectural dilemmas.
- Visual trade-offs matrix (RAM vs Quality vs Battery/Latency).
- Next experiments and action hypotheses with numbered step badges (01, 02, 03).
"""

from typing import Any, Dict, List
from .base import BaseInfographicTemplate, escape_xml


class LoudThinkingTemplate(BaseInfographicTemplate):
    """Template specialized for Solo Loud Thinking, Voice Reflections, and Research Epiphanies."""

    def __init__(self):
        super().__init__(
            template_id="loud_thinking",
            template_name="Solo Loud Thinking & Epiphany Hub"
        )

    def render(self, data: Dict[str, Any]) -> str:
        cat = data.get("category", "HANGOS GONDOLKODÁS • SZÓLÓ REFLEXIÓ")
        dur = data.get("duration", "03:45")
        date_str = data.get("date", "2026. nov. 9.")
        vault_label = data.get("vault_label", "Cephalo On-Device")

        svg: List[str] = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.WIDTH} {self.HEIGHT}" '
            f'width="{self.WIDTH}" height="{self.HEIGHT}" '
            f'style="background:{self.CANVAS_BG}; font-family:{self.FONT_FAMILY};">',
            self.render_defs(),
            self.render_canvas_base(),
            self.render_header(cat, dur, date_str, vault_label, category_icon="💡"),
        ]

        # 1. Conduits from Expanded Hero Hub (Hero right edge at x=458)
        cond = data.get("conduits", {})
        c_fork = cond.get("fork", "KOGNITÍV DILEMMA")
        c_trade = cond.get("tradeoff", "TRADE-OFFS MÁTRIX")
        c_hyp = cond.get("hypothesis", "KÍSÉRLETI HIPOTÉZIS ➔")

        svg.append("""  <!-- RELATIONAL CONDUITS -->""")
        svg.append(self.render_conduit(
            458, 230, 508, 195,
            stroke_color="#f43f5e", marker="arrowCoral", label=c_fork,
            badge_stroke="#fecdd3", label_color="#e11d48", badge_w=128
        ))
        svg.append(self.render_conduit(
            458, 520, 508, 540,
            stroke_color="#0284c7", marker="arrowCyan", label=c_trade,
            badge_stroke="#bae6fd", label_color="#0369a1", badge_w=128
        ))
        svg.append(self.render_conduit(
            918, 540, 948, 440,
            stroke_color="#d97706", marker="arrowAmber", label=c_hyp,
            badge_stroke="#fde68a", label_color="#b45309", badge_w=140
        ))

        # 2. Hero Hub Island (38% visual span: w=410, h=668, x=48, y=70)
        title = data.get("title", "Hangos Gondolkodás Architektúra")
        subtitle = data.get("subtitle", "On-Device Voice Note & Memóriabüdzsé")
        desc_lines = data.get("desc_lines", [
            "Memóriakorlátok és VAD csend-detektálás",
            "tervezése helyi telefonos futtatáshoz."
        ])

        svg.append(f"""  <!-- HERO HUB: CENTRAL EPIPHANY (38% VISUAL SPAN) -->
  <g transform="translate(48, 70)" filter="url(#softCardShadow)">
    <rect width="410" height="668" rx="20" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.5"/>
    <path d="M 0 20 Q 0 0 20 0 L 390 0 Q 410 0 410 20 L 410 8 L 0 8 Z" fill="url(#heroBarGrad)"/>

    <g transform="translate(24, 24)">
      <rect width="176" height="24" rx="6" fill="#eff6ff"/>
      <circle cx="12" cy="12" r="5" fill="#3b82f6"/>
      <text x="24" y="16" font-size="10.5" font-weight="800" fill="#1d4ed8" letter-spacing="0.6">KÖZPONTI FELISMERÉS</text>
      
      <text x="0" y="54" font-size="20" font-weight="900" fill="#0f172a" letter-spacing="-0.4">{escape_xml(title)}</text>
      <text x="0" y="77" font-size="13" font-weight="700" fill="#2563eb">{escape_xml(subtitle)}</text>
      <text x="0" y="100" font-size="11.5" font-weight="500" fill="#64748b">{escape_xml(desc_lines[0] if len(desc_lines) > 0 else '')}</text>
      <text x="0" y="117" font-size="11.5" font-weight="500" fill="#64748b">{escape_xml(desc_lines[1] if len(desc_lines) > 1 else '')}</text>
    </g>""")

        # Monologue Context Box
        speaker_note = data.get("speaker_note", "🎙️ Spontán Hangos Gondolkodás • 1 Beszélő")
        svg.append(f"""    <!-- Monologue Flow Context -->
    <g transform="translate(24, 168)">
      <rect width="362" height="42" rx="10" fill="#f8fafc" stroke="#e2e8f0" stroke-width="1"/>
      <text x="14" y="26" font-size="12" font-weight="800" fill="#334155">{escape_xml(speaker_note)}</text>
      <rect x="290" y="10" width="60" height="22" rx="6" fill="#eff6ff"/>
      <text x="320" y="25" font-size="10" font-weight="800" fill="#2563eb" text-anchor="middle">SOLO</text>
    </g>""")

        # Prominent Central Epiphany Box (The "Core Thesis" blown up for 3-second scannability)
        thesis = data.get("thesis", {
            "tag": "FŐ FELISMERÉS / EPIPHANY",
            "title": "Zéró telefonmelegedés & VAD alvás",
            "body_lines": [
                "A háttérben nem futhat nehéz modell.",
                "Csak diszkrét események és csend-alapú",
                "szakaszos feldolgozás engedélyezett."
            ],
            "conclusion": "➔ <400MB RAM csúcsfogyasztás"
        })
        t_tag = escape_xml(thesis.get("tag", "FŐ FELISMERÉS / EPIPHANY"))
        t_title = escape_xml(thesis.get("title", "Zéró Folyamatos Feldolgozás"))
        t_lines = thesis.get("body_lines", [])
        t_concl = escape_xml(thesis.get("conclusion", "➔ Diszkrét szakaszos feldolgozás"))

        svg.append(f"""    <!-- Core Epiphany Highlight Card -->
    <g transform="translate(24, 226)">
      <rect width="362" height="248" rx="16" fill="#eff6ff" stroke="#bfdbfe" stroke-width="1.5"/>
      <rect x="18" y="18" width="160" height="22" rx="5" fill="#dbeafe"/>
      <text x="98" y="33" font-size="10" font-weight="800" fill="#1d4ed8" text-anchor="middle">{t_tag}</text>
      
      <text x="18" y="68" font-size="17" font-weight="900" fill="#0f172a">{t_title}</text>
      
      <g transform="translate(18, 96)">
        <rect width="326" height="88" rx="8" fill="#ffffff" stroke="#dbeafe" stroke-width="1"/>
        <text x="14" y="26" font-size="12" font-weight="600" fill="#334155">{escape_xml(t_lines[0] if len(t_lines)>0 else '')}</text>
        <text x="14" y="46" font-size="12" font-weight="600" fill="#334155">{escape_xml(t_lines[1] if len(t_lines)>1 else '')}</text>
        <text x="14" y="66" font-size="12" font-weight="600" fill="#334155">{escape_xml(t_lines[2] if len(t_lines)>2 else '')}</text>
      </g>
      
      <rect x="18" y="200" width="326" height="34" rx="8" fill="#dcfce7" stroke="#86efac" stroke-width="1"/>
      <text x="34" y="222" font-size="12" font-weight="900" fill="#15803d">{t_concl}</text>
    </g>""")

        # Spark Cognitive Metrics
        metrics = data.get("metrics", [
            {"val": "<400MB", "label": "RAM CSÚCS", "color": "#0284c7"},
            {"val": "20 kbps", "label": "OPUS AUDIO", "color": "#059669"},
            {"val": "8-10s", "label": "VAD CSEND", "color": "#d97706"}
        ])
        svg.append("""    <!-- Cognitive Constraints & Velocity -->
    <g transform="translate(24, 492)">
      <text x="0" y="10" font-size="10" font-weight="800" fill="#94a3b8" letter-spacing="0.8">HARDVERES KERETEK</text>""")
        x_m = 0
        for m in metrics[:3]:
            m_val = escape_xml(m.get("val", ""))
            m_lbl = escape_xml(m.get("label", ""))
            m_col = m.get("color", "#0284c7")
            svg.append(f"""      <g transform="translate({x_m}, 20)">
        <rect width="112" height="60" rx="10" fill="#f8fafc" stroke="#e2e8f0" stroke-width="1"/>
        <text x="56" y="30" font-size="17" font-weight="900" fill="{m_col}" text-anchor="middle">{m_val}</text>
        <text x="56" y="47" font-size="9" font-weight="800" fill="#64748b" text-anchor="middle">{m_lbl}</text>
      </g>""")
            x_m += 125
        svg.append("    </g>")

        # Vault Status
        v_tag = escape_xml(data.get("vault_tag", "#solo-epiphany #on-device-voice"))
        svg.append(f"""    <!-- Vault Footer Chip -->
    <g transform="translate(24, 608)">
      <rect width="362" height="38" rx="8" fill="#f0fdf4" stroke="#bbf7d0" stroke-width="1"/>
      <circle cx="20" cy="19" r="5" fill="#16a34a"/>
      <text x="34" y="23" font-size="11" font-weight="700" fill="#15803d">Gondolat Rögzítve Cephaloban</text>
      <text x="348" y="23" font-size="10.5" font-weight="800" fill="#0284c7" text-anchor="end">{v_tag}</text>
    </g>
  </g>""")

        # 3. Center Island Top: Cognitive Forks & Dilemmas (Coral: x=508, y=70, w=410, h=314)
        constr = data.get("constraints", {})
        c_title = escape_xml(constr.get("title", "KOGNITÍV DILEMMÁK & VÁLASZTÓVONALAK"))
        c_badge = escape_xml(constr.get("badge", "DÖNTÉSI PONTOK"))
        c_cards = constr.get("cards", [
            {
                "icon": "⚡",
                "title": "iOS Jetsam vs Modellméret",
                "pill": "0.5B SLM DÖNTÉS",
                "sub": "A nagy LLM-ek azonnal elszállnak.",
                "details": ["A háttérfolyamatok memóriakorlátja szigorú;", "csak 0.5B méret engedélyezett."]
            },
            {
                "icon": "🎙️",
                "title": "FLAC vs Opus 20 kbps",
                "pill": "15x TÁRHELY ELŐNY",
                "sub": "Veszteségmentes minőség minimális RAM-on.",
                "details": ["Whisper Mel-filter úgyis szűr;", "a FLAC felesleges tárhelypazarlás."]
            }
        ])

        svg.append(f"""  <!-- COGNITIVE FORKS ISLAND -->
  <g transform="translate(508, 70)" filter="url(#softCardShadow)">
    <rect width="410" height="314" rx="20" fill="#ffffff" stroke="#fecdd3" stroke-width="1.5"/>
    <path d="M 0 20 Q 0 0 20 0 L 390 0 Q 410 0 410 20 L 410 8 L 0 8 Z" fill="url(#coralBarGrad)"/>

    <g transform="translate(24, 20)">
      <circle cx="14" cy="14" r="14" fill="#ffe4e6"/>
      <text x="14" y="19" font-size="14" font-weight="900" text-anchor="middle">🔀</text>
      <text x="38" y="19" font-size="13" font-weight="900" fill="#9f1239" letter-spacing="0.3">{c_title}</text>
      <rect x="282" y="3" width="104" height="22" rx="6" fill="#ffe4e6"/>
      <text x="334" y="17" font-size="10" font-weight="800" fill="#be123c" text-anchor="middle">{c_badge}</text>
    </g>""")

        y_c = 60
        for card in c_cards[:2]:
            icon = card.get("icon", "🔀")
            ctit = escape_xml(card.get("title", ""))
            cpill = escape_xml(card.get("pill", ""))
            csub = escape_xml(card.get("sub", ""))
            cdets = card.get("details", [])
            svg.append(f"""    <g transform="translate(20, {y_c})">
      <rect width="370" height="110" rx="12" fill="#fff1f2" stroke="#fecdd3" stroke-width="1"/>
      <rect x="14" y="14" width="30" height="30" rx="8" fill="#ffe4e6"/>
      <text x="29" y="34" font-size="15" font-weight="900" text-anchor="middle">{icon}</text>
      <text x="54" y="27" font-size="13" font-weight="800" fill="#0f172a">{ctit}</text>
      <rect x="230" y="14" width="126" height="20" rx="6" fill="#fecdd3"/>
      <text x="293" y="27" font-size="9" font-weight="800" fill="#9f1239" text-anchor="middle">{cpill}</text>
      <text x="54" y="47" font-size="11.5" font-weight="700" fill="#be123c">{csub}</text>
      <text x="54" y="66" font-size="11" font-weight="500" fill="#475569">{escape_xml(cdets[0] if len(cdets)>0 else '')}</text>
      <text x="54" y="84" font-size="11" font-weight="500" fill="#475569">{escape_xml(cdets[1] if len(cdets)>1 else '')}</text>
    </g>""")
            y_c += 124
        svg.append("  </g>")

        # 4. Center Island Bottom: Trade-offs Matrix (Cyan/Emerald: x=508, y=414, w=410, h=324)
        svg.append(f"""  <!-- TRADE-OFFS MATRIX ISLAND -->
  <g transform="translate(508, 414)" filter="url(#softCardShadow)">
    <rect width="410" height="324" rx="20" fill="#ffffff" stroke="#bae6fd" stroke-width="1.5"/>
    <path d="M 0 20 Q 0 0 20 0 L 390 0 Q 410 0 410 20 L 410 8 L 0 8 Z" fill="url(#cyanBarGrad)"/>

    <g transform="translate(24, 20)">
      <circle cx="14" cy="14" r="14" fill="#e0f2fe"/>
      <text x="14" y="19" font-size="14" font-weight="900" text-anchor="middle">⚖️</text>
      <text x="38" y="19" font-size="13" font-weight="900" fill="#0369a1" letter-spacing="0.3">TRADE-OFFS: RAM VS MINŐSÉG VS AKKU</text>
      <rect x="312" y="3" width="74" height="22" rx="6" fill="#e0f2fe"/>
      <text x="349" y="17" font-size="10" font-weight="800" fill="#0284c7" text-anchor="middle">MÁTRIX</text>
    </g>""")

        # 3 Trade-off Comparison Rows
        rows = data.get("tradeoff_rows", [
            {
                "dim": "Memória Lábnyom",
                "opt_a": "400 MB (0.5B SLM)",
                "opt_b": "2.4 GB (3B/7B)",
                "verdict": "✓ Jetsam Biztonság",
                "color": "#16a34a"
            },
            {
                "dim": "Akku Kímélet",
                "opt_a": "Csend-VAD Alvás",
                "opt_b": "Folyamatos Polling",
                "verdict": "✓ 12+ Óra Üzemidő",
                "color": "#0284c7"
            },
            {
                "dim": "Kivonatolás",
                "opt_a": "Regex + Diszkrét SLM",
                "opt_b": "Nagy Generatív LLM",
                "verdict": "✓ 98% Pontosság",
                "color": "#7c3aed"
            }
        ])

        y_r = 60
        for r in rows[:3]:
            dim = escape_xml(r.get("dim", ""))
            opt_a = escape_xml(r.get("opt_a", ""))
            opt_b = escape_xml(r.get("opt_b", ""))
            verdict = escape_xml(r.get("verdict", ""))
            col = r.get("color", "#16a34a")

            svg.append(f"""    <g transform="translate(20, {y_r})">
      <rect width="370" height="74" rx="10" fill="#f0f9ff" stroke="#bae6fd" stroke-width="1"/>
      <text x="16" y="24" font-size="12" font-weight="800" fill="#0f172a">{dim}</text>
      <rect x="238" y="10" width="118" height="20" rx="5" fill="#ffffff" stroke="#bae6fd"/>
      <text x="297" y="24" font-size="9.5" font-weight="800" fill="{col}" text-anchor="middle">{verdict}</text>
      <text x="16" y="47" font-size="11" font-weight="700" fill="#0284c7">Kiválasztva: {opt_a}</text>
      <text x="16" y="63" font-size="10" font-weight="500" fill="#64748b">Elvetve: {opt_b}</text>
    </g>""")
            y_r += 82
        svg.append("  </g>")

        # 5. Right Island: Next Experiments & Action Hypotheses (Amber/Gold: x=948, y=70, w=284, h=668)
        road = data.get("roadmap", {})
        r_title = escape_xml(road.get("title", "KÍSÉRLETEK & HIPOTÉZISEK"))
        r_items = road.get("items", [
            {
                "title": "Silero VAD Küszöb Teszt",
                "owner": "HIPOTÉZIS 01",
                "pill": "MA ESTE",
                "desc_lines": ["8-10 mp csend hangos háttérben;", "tesztelni kávézóban és utcán."],
                "deadline": "🎯 Cél: <80ms késleltetés"
            },
            {
                "title": "Opus 16 vs 24 kbps Teszt",
                "owner": "HIPOTÉZIS 02",
                "pill": "HOLNAP",
                "desc_lines": ["Whisper int8 szómegértési arány", "mindkét mintán."],
                "deadline": "🎯 Cél: 95%+ pontosság"
            },
            {
                "title": "SQLite Vektor Indexelés",
                "owner": "HIPOTÉZIS 03",
                "pill": "SZERDA",
                "desc_lines": ["sqlite-vec bővítmény mérése", "iOS tesztkörnyezetben."],
                "deadline": "🎯 Cél: <5ms válaszidő"
            }
        ])

        svg.append(f"""  <!-- NEXT EXPERIMENTS ISLAND -->
  <g transform="translate(948, 70)" filter="url(#softCardShadow)">
    <rect width="284" height="668" rx="20" fill="#ffffff" stroke="#fde68a" stroke-width="1.5"/>
    <path d="M 0 20 Q 0 0 20 0 L 264 0 Q 284 0 284 20 L 284 8 L 0 8 Z" fill="url(#amberBarGrad)"/>

    <g transform="translate(18, 20)">
      <circle cx="14" cy="14" r="14" fill="#fef3c7"/>
      <text x="14" y="19" font-size="14" font-weight="900" text-anchor="middle">🧪</text>
      <text x="38" y="19" font-size="12" font-weight="900" fill="#92400e" letter-spacing="0.3">{r_title}</text>
    </g>

    <g transform="translate(18, 62)">
      <text x="0" y="10" font-size="10" font-weight="800" fill="#b45309" letter-spacing="0.8">SZAKASZOS VALIDÁLÁS</text>
    </g>""")

        y_t = 84
        for idx, it in enumerate(r_items[:3], 1):
            owner = escape_xml(it.get("owner", f"HIPOTÉZIS 0{idx}"))
            pill = escape_xml(it.get("pill", "TESZT"))
            it_tit = escape_xml(it.get("title", ""))
            it_lines = it.get("desc_lines", [])
            dl = escape_xml(it.get("deadline", ""))

            svg.append(f"""    <g transform="translate(16, {y_t})">
      <rect width="252" height="154" rx="12" fill="#fffbeb" stroke="#fef3c7" stroke-width="1.5"/>
      <rect width="5" height="154" rx="2" fill="#d97706"/>
      
      <g transform="translate(14, 16)">
        <circle cx="10" cy="10" r="11" fill="#d97706"/>
        <text x="10" y="14" font-size="10" font-weight="900" fill="#ffffff" text-anchor="middle">0{idx}</text>
        <text x="28" y="14" font-size="11" font-weight="800" fill="#0f172a">{owner}</text>
      </g>
      
      <rect x="160" y="13" width="78" height="20" rx="6" fill="#fef3c7"/>
      <text x="199" y="27" font-size="9" font-weight="800" fill="#b45309" text-anchor="middle">{pill}</text>
      
      <text x="14" y="58" font-size="12.5" font-weight="800" fill="#0f172a">{it_tit}</text>
      <text x="14" y="78" font-size="11" font-weight="500" fill="#475569">{escape_xml(it_lines[0] if len(it_lines)>0 else '')}</text>
      <text x="14" y="94" font-size="11" font-weight="500" fill="#475569">{escape_xml(it_lines[1] if len(it_lines)>1 else '')}</text>
      
      <g transform="translate(14, 112)">
        <rect width="224" height="28" rx="6" fill="#ffffff" stroke="#fde68a" stroke-width="1"/>
        <text x="10" y="18" font-size="10.5" font-weight="800" fill="#b45309">{dl}</text>
      </g>
    </g>""")
            if y_t < 400:
                svg.append(f'    <path d="M 142 {y_t+154} L 142 {y_t+172}" stroke="#d97706" stroke-width="2" stroke-dasharray="3,3"/>')
            y_t += 172

        svg.append("""    <g transform="translate(16, 604)">
      <rect width="252" height="42" rx="8" fill="#f0fdf4" stroke="#bbf7d0" stroke-width="1"/>
      <circle cx="18" cy="21" r="5" fill="#16a34a"/>
      <text x="32" y="25" font-size="11" font-weight="800" fill="#15803d">Kísérleti Napló Nyitva ✓</text>
    </g>
  </g>""")

        svg.append(self.render_footer())
        svg.append("</svg>")
        return "\n".join(svg)
