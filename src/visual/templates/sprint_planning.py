# -*- coding: utf-8 -*-
"""
Sprint Planning & Technical Sync Specialized Infographic Template.
Focuses on:
- Sprint objective & capacity/velocity metrics in Hero Hub.
- Priority deliverables bento blocks with story points and dev owners.
- Technical debt & architectural enablers (anti-slop, clean refactor, memory safety).
- Blocker and risk alert pills with explicit mitigations and contingency assignees.
"""

from typing import Any, Dict, List
from .base import BaseInfographicTemplate, escape_xml


class SprintPlanningTemplate(BaseInfographicTemplate):
    """Template specialized for Sprint Planning, Backlog Refinement, and Tech Syncs."""

    def __init__(self):
        super().__init__(
            template_id="sprint_planning",
            template_name="Sprint Planning & Technical Sync"
        )

    def render(self, data: Dict[str, Any]) -> str:
        cat = data.get("category", "SPRINT 42 TERVEZÉS • CSAPATSZINKRON")
        dur = data.get("duration", "45:00")
        date_str = data.get("date", "2026. nov. 14.")
        vault_label = data.get("vault_label", "Cephalo Agile Board")

        svg: List[str] = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.WIDTH} {self.HEIGHT}" '
            f'width="{self.WIDTH}" height="{self.HEIGHT}" '
            f'style="background:{self.CANVAS_BG}; font-family:{self.FONT_FAMILY};">',
            self.render_defs(),
            self.render_canvas_base(),
            self.render_header(cat, dur, date_str, vault_label, category_icon="⚡"),
        ]

        # 1. Conduits
        cond = data.get("conduits", {})
        c_del = cond.get("deliver", "ELSŐDLEGES SZÁLLÍTÁS")
        c_arch = cond.get("arch", "ARCHITEKTÚRA & ENABLER")
        c_risk = cond.get("risk", "KOCKÁZATOK & BLOKKOLÓK ➔")

        svg.append("""  <!-- RELATIONAL CONDUITS -->""")
        svg.append(self.render_conduit(
            402, 230, 452, 195,
            stroke_color="#0284c7", marker="arrowCyan", label=c_del,
            badge_stroke="#bae6fd", label_color="#0369a1", badge_w=144
        ))
        svg.append(self.render_conduit(
            402, 520, 452, 540,
            stroke_color="#4f46e5", marker="arrowIndigo", label=c_arch,
            badge_stroke="#c7d2fe", label_color="#4338ca", badge_w=152
        ))
        svg.append(self.render_conduit(
            882, 540, 912, 440,
            stroke_color="#e11d48", marker="arrowCoral", label=c_risk,
            badge_stroke="#fecdd3", label_color="#be123c", badge_w=156
        ))

        # 2. Hero Hub Island (Left: w=354, h=668, x=48, y=70)
        title = data.get("title", "Sprint 42 Célok & Végrehajtás")
        subtitle = data.get("subtitle", "2 Hetes Ciklus • Q4 Fő Szállítás")
        desc_lines = data.get("desc_lines", [
            "Az On-Device Plaud Replica teljes MVP",
            "szintre emelése és Cephalo élesítése."
        ])

        svg.append(f"""  <!-- HERO HUB: SPRINT GOAL -->
  <g transform="translate(48, 70)" filter="url(#softCardShadow)">
    <rect width="354" height="668" rx="20" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.5"/>
    <path d="M 0 20 Q 0 0 20 0 L 334 0 Q 354 0 354 20 L 354 8 L 0 8 Z" fill="url(#heroBarGrad)"/>

    <g transform="translate(24, 24)">
      <rect width="160" height="24" rx="6" fill="#eff6ff"/>
      <circle cx="12" cy="12" r="5" fill="#3b82f6"/>
      <text x="24" y="16" font-size="10.5" font-weight="800" fill="#1d4ed8" letter-spacing="0.6">SPRINT KÖZPONT</text>
      
      <text x="0" y="52" font-size="19" font-weight="900" fill="#0f172a" letter-spacing="-0.4">{escape_xml(title)}</text>
      <text x="0" y="74" font-size="12.5" font-weight="700" fill="#2563eb">{escape_xml(subtitle)}</text>
      <text x="0" y="96" font-size="11.5" font-weight="500" fill="#64748b">{escape_xml(desc_lines[0] if len(desc_lines) > 0 else '')}</text>
      <text x="0" y="112" font-size="11.5" font-weight="500" fill="#64748b">{escape_xml(desc_lines[1] if len(desc_lines) > 1 else '')}</text>
    </g>""")

        # Sprint Team Leads / Pods
        parts = data.get("participants", [
            {"name": "Balázs (Scrum Master)", "note": "Kapacitás & szállítási ütemterv", "avatar": "B", "color": "#0284c7"},
            {"name": "Máté (Tech Lead)", "note": "CTranslate2 & SQLite Vault stabilitás", "avatar": "M", "color": "#4f46e5"}
        ])
        svg.append("""    <!-- Sprint Pod Facilitators -->
    <g transform="translate(24, 168)">
      <text x="0" y="10" font-size="10" font-weight="800" fill="#94a3b8" letter-spacing="0.8">SPRINT VEZETŐK</text>""")
        y_p = 22
        for p in parts[:2]:
            p_name = escape_xml(p.get("name", ""))
            p_note = escape_xml(p.get("note", ""))
            p_av = escape_xml(p.get("avatar", "P"))
            p_col = p.get("color", "#0284c7")
            svg.append(f"""      <g transform="translate(0, {y_p})">
        <rect width="306" height="56" rx="12" fill="#f8fafc" stroke="#e2e8f0" stroke-width="1"/>
        <circle cx="28" cy="28" r="16" fill="{p_col}"/>
        <text x="28" y="33" font-size="13" font-weight="900" fill="#ffffff" text-anchor="middle">{p_av}</text>
        <text x="54" y="23" font-size="12.5" font-weight="800" fill="#0f172a">{p_name}</text>
        <text x="54" y="41" font-size="11" font-weight="600" fill="#2563eb">{p_note}</text>
      </g>""")
            y_p += 66
        svg.append("    </g>")

        # Sprint Objective Box
        thesis = data.get("thesis", {
            "tag": "SPRINT FŐ CÉLKITŰZÉS",
            "title": "On-Device MVP & Hangfeldolgozás",
            "body_lines": [
                "A mikrofon VAD pufferelésének befejezése,",
                "lokális Whisper átirat és algoritmikus kivonat",
                "szállítása a pénteki demonstrációra."
            ],
            "conclusion": "➔ 100% Offline Működés"
        })
        t_tag = escape_xml(thesis.get("tag", "SPRINT FŐ CÉL"))
        t_title = escape_xml(thesis.get("title", "Teljes On-Device Pipeline"))
        t_lines = thesis.get("body_lines", [])
        t_concl = escape_xml(thesis.get("conclusion", "➔ Pénteki Záró Demó"))

        svg.append(f"""    <!-- Sprint Objective Card -->
    <g transform="translate(24, 342)">
      <rect width="306" height="142" rx="14" fill="#eff6ff" stroke="#bfdbfe" stroke-width="1.5"/>
      <rect x="14" y="14" width="124" height="20" rx="4" fill="#dbeafe"/>
      <text x="76" y="28" font-size="9.5" font-weight="800" fill="#1d4ed8" text-anchor="middle">{t_tag}</text>
      <text x="14" y="56" font-size="14.5" font-weight="900" fill="#0f172a">{t_title}</text>
      <text x="14" y="78" font-size="11.5" font-weight="500" fill="#334155">{escape_xml(t_lines[0] if len(t_lines)>0 else '')}</text>
      <text x="14" y="96" font-size="11.5" font-weight="500" fill="#334155">{escape_xml(t_lines[1] if len(t_lines)>1 else '')}</text>
      <text x="14" y="114" font-size="11.5" font-weight="500" fill="#334155">{escape_xml(t_lines[2] if len(t_lines)>2 else '')}</text>
      <text x="14" y="132" font-size="11.5" font-weight="800" fill="#0284c7">{t_concl}</text>
    </g>""")

        # Velocity & Capacity Metrics
        metrics = data.get("metrics", [
            {"val": "48 SP", "label": "KAPACITÁS", "color": "#0284c7"},
            {"val": "100%", "label": "ELÉRHETŐSÉG", "color": "#059669"},
            {"val": "2 Alert", "label": "BLOKKOLÓK", "color": "#e11d48"}
        ])
        svg.append("""    <!-- Velocity Metrics -->
    <g transform="translate(24, 506)">
      <text x="0" y="10" font-size="10" font-weight="800" fill="#94a3b8" letter-spacing="0.8">SPRINT VELOCITY</text>""")
        x_m = 0
        for m in metrics[:3]:
            m_val = escape_xml(m.get("val", ""))
            m_lbl = escape_xml(m.get("label", ""))
            m_col = m.get("color", "#0284c7")
            svg.append(f"""      <g transform="translate({x_m}, 22)">
        <rect width="96" height="54" rx="10" fill="#f8fafc" stroke="#e2e8f0" stroke-width="1"/>
        <text x="48" y="26" font-size="16" font-weight="900" fill="{m_col}" text-anchor="middle">{m_val}</text>
        <text x="48" y="42" font-size="9" font-weight="800" fill="#64748b" text-anchor="middle">{m_lbl}</text>
      </g>""")
            x_m += 105
        svg.append("    </g>")

        # Vault Status
        v_tag = escape_xml(data.get("vault_tag", "#sprint-42 #agile-board"))
        svg.append(f"""    <!-- Vault Footer Chip -->
    <g transform="translate(24, 608)">
      <rect width="306" height="38" rx="8" fill="#f0fdf4" stroke="#bbf7d0" stroke-width="1"/>
      <circle cx="20" cy="19" r="5" fill="#16a34a"/>
      <text x="34" y="23" font-size="11" font-weight="700" fill="#15803d">Agilis Feladatkatalógus</text>
      <text x="292" y="23" font-size="10.5" font-weight="800" fill="#0284c7" text-anchor="end">{v_tag}</text>
    </g>
  </g>""")

        # 3. Center Island Top: Priority Deliverables Bento (Cyan/Sky: x=452, y=70, w=430, h=314)
        constr = data.get("constraints", {})
        c_title = escape_xml(constr.get("title", "ELSŐDLEGES SZÁLLÍTANDÓK (USER STORIES)"))
        c_badge = escape_xml(constr.get("badge", "32 STORY POINTS"))
        c_cards = constr.get("cards", [
            {
                "icon": "🎙️",
                "title": "Whisper STT CTranslate2 Integráció",
                "pill": "13 SP • DEV",
                "sub": "Valós idejű magyar és többnyelvű átirat.",
                "details": ["<1.2s késleltetés és <150MB memória lábnyom;", "offline futás NUC és telefon hardveren."]
            },
            {
                "icon": "⚡",
                "title": "Algoritmikus Mindmap & Kiemelés",
                "pill": "8 SP • CORE",
                "sub": "Zero-LLM feladatkinyerés regex alapon.",
                "details": ["100% determinisztikus futás <2ms alatt;", "teljes körű regressziós tesztkészlet."]
            }
        ])

        svg.append(f"""  <!-- PRIORITY DELIVERABLES ISLAND -->
  <g transform="translate(452, 70)" filter="url(#softCardShadow)">
    <rect width="430" height="314" rx="20" fill="#ffffff" stroke="#bae6fd" stroke-width="1.5"/>
    <path d="M 0 20 Q 0 0 20 0 L 410 0 Q 430 0 430 20 L 430 8 L 0 8 Z" fill="url(#cyanBarGrad)"/>

    <g transform="translate(24, 20)">
      <circle cx="14" cy="14" r="14" fill="#e0f2fe"/>
      <text x="14" y="19" font-size="14" font-weight="900" text-anchor="middle">📦</text>
      <text x="38" y="19" font-size="13" font-weight="900" fill="#0369a1" letter-spacing="0.3">{c_title}</text>
      <rect x="290" y="3" width="102" height="22" rx="6" fill="#e0f2fe"/>
      <text x="341" y="17" font-size="10" font-weight="800" fill="#0284c7" text-anchor="middle">{c_badge}</text>
    </g>""")

        y_c = 60
        for card in c_cards[:2]:
            icon = card.get("icon", "📦")
            ctit = escape_xml(card.get("title", ""))
            cpill = escape_xml(card.get("pill", ""))
            csub = escape_xml(card.get("sub", ""))
            cdets = card.get("details", [])
            svg.append(f"""    <g transform="translate(20, {y_c})">
      <rect width="390" height="110" rx="12" fill="#f0f9ff" stroke="#bae6fd" stroke-width="1"/>
      <rect x="14" y="14" width="30" height="30" rx="8" fill="#e0f2fe"/>
      <text x="29" y="34" font-size="15" font-weight="900" text-anchor="middle">{icon}</text>
      <text x="54" y="27" font-size="13.5" font-weight="800" fill="#0f172a">{ctit}</text>
      <rect x="250" y="14" width="126" height="20" rx="6" fill="#bae6fd"/>
      <text x="313" y="27" font-size="9" font-weight="800" fill="#0369a1" text-anchor="middle">{cpill}</text>
      <text x="54" y="47" font-size="11.5" font-weight="700" fill="#0284c7">{csub}</text>
      <text x="54" y="66" font-size="11.5" font-weight="500" fill="#475569">{escape_xml(cdets[0] if len(cdets)>0 else '')}</text>
      <text x="54" y="84" font-size="11.5" font-weight="500" fill="#475569">{escape_xml(cdets[1] if len(cdets)>1 else '')}</text>
    </g>""")
            y_c += 124
        svg.append("  </g>")

        # 4. Center Island Bottom: Technical Debt & Architectural Enablers (Indigo: x=452, y=414, w=430, h=324)
        pipe = data.get("pipeline", {})
        p_title = escape_xml(pipe.get("title", "TECHNIKAI ADÓSSÁG & ARCHITEKTÚRA"))
        p_badge = escape_xml(pipe.get("badge", "16 SP ENABLER"))
        p_steps = pipe.get("steps", [
            {
                "num": "1",
                "title": "Anti-Slop Kódtisztítás & Refaktor",
                "desc": "Duplikált wrapper rétegek és üres segédfüggvények kiirtása."
            },
            {
                "num": "2",
                "title": "Linux Kernel Konvenciók Alkalmazása",
                "desc": "Max 3 szint indentáció, korai visszatérések, explicit hibakezelés."
            },
            {
                "num": "3",
                "title": "SQLite Vault Tranzakció Biztonság",
                "desc": "Szigorú típusellenőrzés és migrációs integritási tesztek."
            },
            {
                "num": "✓",
                "title": "Produkciós Készültség & Benchmarking",
                "desc": "Automata terheléses teszt és RAM profilozás rögzítve.",
                "is_final": True
            }
        ])

        svg.append(f"""  <!-- TECHNICAL DEBT & ENABLERS ISLAND -->
  <g transform="translate(452, 414)" filter="url(#softCardShadow)">
    <rect width="430" height="324" rx="20" fill="#ffffff" stroke="#c7d2fe" stroke-width="1.5"/>
    <path d="M 0 20 Q 0 0 20 0 L 410 0 Q 430 0 430 20 L 430 8 L 0 8 Z" fill="url(#purpleBarGrad)"/>

    <g transform="translate(24, 20)">
      <circle cx="14" cy="14" r="14" fill="#ede9fe"/>
      <text x="14" y="19" font-size="14" font-weight="900" text-anchor="middle">🛠️</text>
      <text x="38" y="19" font-size="13" font-weight="900" fill="#5b21b6" letter-spacing="0.3">{p_title}</text>
      <rect x="278" y="3" width="104" height="22" rx="6" fill="#ede9fe"/>
      <text x="330" y="17" font-size="10" font-weight="800" fill="#6d28d9" text-anchor="middle">{p_badge}</text>
    </g>""")

        y_s = 54
        for s in p_steps[:4]:
            num = escape_xml(s.get("num", "1"))
            stit = escape_xml(s.get("title", ""))
            sdesc = escape_xml(s.get("desc", ""))
            is_final = s.get("is_final", False)

            card_bg = "#ecfdf5" if is_final else "#f5f3ff"
            card_stroke = "#a7f3d0" if is_final else "#ddd6fe"
            c_fill = "#16a34a" if is_final else "#7c3aed"
            tit_col = "#15803d" if is_final else "#0f172a"
            desc_col = "#166534" if is_final else "#475569"

            svg.append(f"""    <g transform="translate(20, {y_s})">
      <rect width="390" height="54" rx="10" fill="{card_bg}" stroke="{card_stroke}" stroke-width="{'1.5' if is_final else '1'}"/>
      <circle cx="26" cy="27" r="13" fill="{c_fill}"/>
      <text x="26" y="32" font-size="11.5" font-weight="900" fill="#ffffff" text-anchor="middle">{num}</text>
      <text x="48" y="22" font-size="12.5" font-weight="800" fill="{tit_col}">{stit}</text>
      <text x="48" y="40" font-size="11" font-weight="500" fill="{desc_col}">{sdesc}</text>
    </g>""")
            if y_s < 220:
                svg.append(f'    <path d="M 215 {y_s+54} L 215 {y_s+64}" stroke="#7c3aed" stroke-width="2" stroke-dasharray="2,2"/>')
            y_s += 64
        svg.append("  </g>")

        # 5. Right Island: Blockers & Risk Alert Pills (Coral/Amber: x=912, y=70, w=320, h=668)
        road = data.get("roadmap", {})
        r_title = escape_xml(road.get("title", "BLOKKOLÓK & KOCKÁZATOK"))
        r_sec = escape_xml(road.get("section", "FIGYELMEZTETÉSEK & MITIGÁCIÓ"))
        r_items = road.get("items", [
            {
                "owner": "PÉTER [SYS]",
                "avatar": "P",
                "pill": "BLOKKOLÓ",
                "title": "Teszthardver Szállítási Késés",
                "desc_lines": ["Az Intel NUC vámkezelése csúszik.", "Mitigáció: Docker konténeres emuláció."],
                "deadline": "🚨 Kritikus hatás"
            },
            {
                "owner": "TAMÁS [LEAD]",
                "avatar": "T",
                "pill": "FIGYELEM",
                "title": "iOS Háttérhang Korlátozás",
                "desc_lines": ["Zárolt képernyőnél leállhat a hang.", "Mitigáció: Background audio entitlement."],
                "deadline": "⚠️ Közepes kockázat"
            },
            {
                "owner": "AUDIT CSAPAT",
                "avatar": "✓",
                "pill": "FELOLDVA",
                "title": "Belső Biztonsági Vizsgálat",
                "desc_lines": ["A C-szintű biztonsági jóváhagyás", "hiánytalanul megérkezett."],
                "deadline": "✓ Teljesített feltétel"
            }
        ])
        r_foot = escape_xml(road.get("footer_badge", "Sprint Zárás: Nov. 27. 17:00 ✓"))

        svg.append(f"""  <!-- BLOCKERS & RISKS ISLAND -->
  <g transform="translate(912, 70)" filter="url(#softCardShadow)">
    <rect width="320" height="668" rx="20" fill="#ffffff" stroke="#fecdd3" stroke-width="1.5"/>
    <path d="M 0 20 Q 0 0 20 0 L 300 0 Q 320 0 320 20 L 320 8 L 0 8 Z" fill="url(#coralBarGrad)"/>

    <g transform="translate(20, 20)">
      <circle cx="14" cy="14" r="14" fill="#ffe4e6"/>
      <text x="14" y="19" font-size="14" font-weight="900" text-anchor="middle">🚨</text>
      <text x="38" y="19" font-size="12.5" font-weight="900" fill="#9f1239" letter-spacing="0.3">{r_title}</text>
    </g>

    <g transform="translate(20, 62)">
      <text x="0" y="10" font-size="10" font-weight="800" fill="#be123c" letter-spacing="0.8">{r_sec}</text>
    </g>""")

        y_t = 84
        for it in r_items[:3]:
            owner = escape_xml(it.get("owner", ""))
            av = escape_xml(it.get("avatar", "!"))
            pill = escape_xml(it.get("pill", "ALERT"))
            it_tit = escape_xml(it.get("title", ""))
            it_lines = it.get("desc_lines", [])
            dl = escape_xml(it.get("deadline", ""))

            if pill in ["BLOKKOLÓ", "CRITICAL", "BLOCKER"]:
                acc_bar = "#e11d48"
                av_bg = "#e11d48"
                pill_bg = "#ffe4e6"
                pill_text = "#be123c"
                card_bg = "#fff1f2"
                card_stroke = "#fecdd3"
            elif pill in ["FIGYELEM", "WARNING", "RISK"]:
                acc_bar = "#d97706"
                av_bg = "#d97706"
                pill_bg = "#fef3c7"
                pill_text = "#b45309"
                card_bg = "#fffbeb"
                card_stroke = "#fde68a"
            else:
                acc_bar = "#16a34a"
                av_bg = "#16a34a"
                pill_bg = "#dcfce7"
                pill_text = "#15803d"
                card_bg = "#f0fdf4"
                card_stroke = "#bbf7d0"

            svg.append(f"""    <g transform="translate(18, {y_t})">
      <rect width="284" height="154" rx="12" fill="{card_bg}" stroke="{card_stroke}" stroke-width="1.5"/>
      <rect width="5" height="154" rx="2" fill="{acc_bar}"/>
      
      <g transform="translate(16, 16)">
        <circle cx="10" cy="10" r="11" fill="{av_bg}"/>
        <text x="10" y="15" font-size="10" font-weight="900" fill="#ffffff" text-anchor="middle">{av}</text>
        <text x="28" y="14" font-size="11.5" font-weight="800" fill="#0f172a">{owner}</text>
      </g>
      
      <rect x="188" y="13" width="82" height="20" rx="6" fill="{pill_bg}"/>
      <text x="229" y="27" font-size="9" font-weight="800" fill="{pill_text}" text-anchor="middle">{pill}</text>
      
      <text x="16" y="58" font-size="13" font-weight="800" fill="#0f172a">{it_tit}</text>
      <text x="16" y="78" font-size="11.5" font-weight="500" fill="#475569">{escape_xml(it_lines[0] if len(it_lines)>0 else '')}</text>
      <text x="16" y="94" font-size="11.5" font-weight="500" fill="#475569">{escape_xml(it_lines[1] if len(it_lines)>1 else '')}</text>
      
      <g transform="translate(16, 112)">
        <rect width="252" height="28" rx="6" fill="#ffffff" stroke="{card_stroke}" stroke-width="1"/>
        <text x="12" y="18" font-size="11" font-weight="800" fill="{acc_bar}">{dl}</text>
      </g>
    </g>""")
            if y_t < 400:
                svg.append(f'    <path d="M 160 {y_t+154} L 160 {y_t+172}" stroke="{acc_bar}" stroke-width="2" stroke-dasharray="3,3"/>')
            y_t += 172

        svg.append(f"""    <g transform="translate(18, 604)">
      <rect width="284" height="42" rx="8" fill="#f0fdf4" stroke="#bbf7d0" stroke-width="1"/>
      <circle cx="18" cy="21" r="5" fill="#16a34a"/>
      <text x="32" y="25" font-size="11.5" font-weight="800" fill="#15803d">{r_foot}</text>
    </g>
  </g>""")

        svg.append(self.render_footer())
        svg.append("</svg>")
        return "\n".join(svg)
