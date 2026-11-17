# -*- coding: utf-8 -*-
"""
Client Meeting & Call Specialized Infographic Template.
Focuses on:
- Client non-negotiables & strict constraints (zero cloud, immediate audio purge).
- Decision consensus & architecture agreements.
- Deliverables roadmap with explicit assignee pills and deadline chips.
"""

from typing import Any, Dict, List
from .base import BaseInfographicTemplate, escape_xml


class ClientMeetingTemplate(BaseInfographicTemplate):
    """Template specialized for Client Meetings, Partner Calls, and Discovery Syncs."""

    def __init__(self):
        super().__init__(
            template_id="client_meeting",
            template_name="Client Meeting & Non-Negotiables"
        )

    def render(self, data: Dict[str, Any]) -> str:
        cat = data.get("category", "ÜGYFÉL MEGBESZÉLÉS • KÖVETELMÉNYEK")
        dur = data.get("duration", "04:12")
        date_str = data.get("date", "2026. nov. 9.")
        vault_label = data.get("vault_label", "Cephalo On-Device")

        svg: List[str] = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.WIDTH} {self.HEIGHT}" '
            f'width="{self.WIDTH}" height="{self.HEIGHT}" '
            f'style="background:{self.CANVAS_BG}; font-family:{self.FONT_FAMILY};">',
            self.render_defs(),
            self.render_canvas_base(),
            self.render_header(cat, dur, date_str, vault_label, category_icon="📞"),
        ]

        # 1. Conduits
        cond = data.get("conduits", {})
        c_req = cond.get("req", "KÖVETELMÉNYEK")
        c_arch = cond.get("arch", "ARCHITEKTÚRA")
        c_enf = cond.get("enforce", "KÉNYSZERÍTI: OFFLINE")
        c_del = cond.get("deliver", "SZÁLLÍTJA ➔")

        svg.append("""  <!-- RELATIONAL CONDUITS -->""")
        svg.append(self.render_conduit(
            402, 230, 452, 195,
            stroke_color="#f43f5e", marker="arrowCoral", label=c_req,
            badge_stroke="#fecdd3", label_color="#e11d48", badge_w=108
        ))
        svg.append(self.render_conduit(
            402, 520, 452, 540,
            stroke_color="#0284c7", marker="arrowCyan", label=c_arch,
            badge_stroke="#bae6fd", label_color="#0369a1", badge_w=108
        ))
        # Direct constraint to architecture vertical conduit
        svg.append(f"""  <path d="M 667 384 L 667 414" fill="none" stroke="#e11d48" stroke-width="2" marker-end="url(#arrowCyan)"/>
  <g transform="translate(667, 399)" filter="url(#badgeShadow)">
    <rect x="-70" y="-10" width="140" height="20" rx="10" fill="#ffffff" stroke="#fecdd3" stroke-width="1.5"/>
    <text x="0" y="4" font-size="9" font-weight="800" fill="#be123c" text-anchor="middle">{escape_xml(c_enf)}</text>
  </g>""")
        svg.append(self.render_conduit(
            882, 540, 912, 440,
            stroke_color="#d97706", marker="arrowAmber", label=c_del,
            badge_stroke="#fde68a", label_color="#b45309", badge_w=96
        ))

        # 2. Hero Hub Island (Left: x=48, y=70, w=354, h=668)
        title = data.get("title", "Ügyfélszolgálati Tudásbázis")
        subtitle = data.get("subtitle", "Belső Offline AI Motor Specifikáció")
        desc_lines = data.get("desc_lines", [
            "Specifikáció és végrehajtási terv a",
            "pénteki igazgatósági élő bemutatóhoz."
        ])

        svg.append(f"""  <!-- HERO HUB: CLIENT CONTEXT -->
  <g transform="translate(48, 70)" filter="url(#softCardShadow)">
    <rect width="354" height="668" rx="20" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.5"/>
    <path d="M 0 20 Q 0 0 20 0 L 334 0 Q 354 0 354 20 L 354 8 L 0 8 Z" fill="url(#heroBarGrad)"/>

    <g transform="translate(24, 24)">
      <rect width="146" height="24" rx="6" fill="#eff6ff"/>
      <circle cx="12" cy="12" r="5" fill="#3b82f6"/>
      <text x="24" y="16" font-size="10.5" font-weight="800" fill="#1d4ed8" letter-spacing="0.6">ÜGYFÉL KONSZENZUS</text>
      
      <text x="0" y="52" font-size="19" font-weight="900" fill="#0f172a" letter-spacing="-0.4">{escape_xml(title)}</text>
      <text x="0" y="74" font-size="12.5" font-weight="700" fill="#2563eb">{escape_xml(subtitle)}</text>
      <text x="0" y="96" font-size="11.5" font-weight="500" fill="#64748b">{escape_xml(desc_lines[0] if len(desc_lines) > 0 else '')}</text>
      <text x="0" y="112" font-size="11.5" font-weight="500" fill="#64748b">{escape_xml(desc_lines[1] if len(desc_lines) > 1 else '')}</text>
    </g>""")

        # Participants
        parts = data.get("participants", [
            {"name": "Tamás (Megbízó)", "note": "Követeli: 100% felhőmentesség & audit", "avatar": "T", "color": "#3b82f6"},
            {"name": "Gábor (Tech Lead)", "note": "Garantálja: Lokális Whisper & Qwen SLM", "avatar": "G", "color": "#10b981"}
        ])
        svg.append("""    <!-- Key Stakeholders -->
    <g transform="translate(24, 168)">
      <text x="0" y="10" font-size="10" font-weight="800" fill="#94a3b8" letter-spacing="0.8">TÁRGYALÓ PARTNEREK</text>""")
        y_p = 22
        for p in parts[:2]:
            p_name = escape_xml(p.get("name", ""))
            p_note = escape_xml(p.get("note", ""))
            p_av = escape_xml(p.get("avatar", "P"))
            p_col = p.get("color", "#3b82f6")
            svg.append(f"""      <g transform="translate(0, {y_p})">
        <rect width="306" height="56" rx="12" fill="#f8fafc" stroke="#e2e8f0" stroke-width="1"/>
        <circle cx="28" cy="28" r="16" fill="{p_col}"/>
        <text x="28" y="33" font-size="13" font-weight="900" fill="#ffffff" text-anchor="middle">{p_av}</text>
        <text x="54" y="23" font-size="12.5" font-weight="800" fill="#0f172a">{p_name}</text>
        <text x="54" y="41" font-size="11" font-weight="600" fill="#2563eb">{p_note}</text>
      </g>""")
            y_p += 66
        svg.append("    </g>")

        # Core Non-Negotiable Thesis
        thesis = data.get("thesis", {
            "tag": "FŐ TÉZIS",
            "title": "Zéró felhőkitettség",
            "body_lines": [
                "A banki és ügyfélszolgálati",
                "adatok soha nem hagyhatják el",
                "a vállalat belső szervereit."
            ],
            "conclusion": "➔ 100% On-Device / Helyi feldolgozás"
        })
        t_tag = escape_xml(thesis.get("tag", "KLIENS NEM-ALKUKÉPES"))
        t_title = escape_xml(thesis.get("title", "Zéró Külső Adatszivárgás"))
        t_lines = thesis.get("body_lines", [])
        t_concl = escape_xml(thesis.get("conclusion", "➔ Lokális futtatás kötelező"))

        svg.append(f"""    <!-- Non-Negotiable Commitment -->
    <g transform="translate(24, 342)">
      <rect width="306" height="142" rx="14" fill="#eff6ff" stroke="#bfdbfe" stroke-width="1.5"/>
      <rect x="14" y="14" width="90" height="20" rx="4" fill="#dbeafe"/>
      <text x="59" y="28" font-size="9.5" font-weight="800" fill="#1d4ed8" text-anchor="middle">{t_tag}</text>
      <text x="14" y="56" font-size="14.5" font-weight="900" fill="#0f172a">{t_title}</text>
      <text x="14" y="78" font-size="11.5" font-weight="500" fill="#334155">{escape_xml(t_lines[0] if len(t_lines)>0 else '')}</text>
      <text x="14" y="96" font-size="11.5" font-weight="500" fill="#334155">{escape_xml(t_lines[1] if len(t_lines)>1 else '')}</text>
      <text x="14" y="114" font-size="11.5" font-weight="500" fill="#334155">{escape_xml(t_lines[2] if len(t_lines)>2 else '')}</text>
      <text x="14" y="132" font-size="11.5" font-weight="800" fill="#0284c7">{t_concl}</text>
    </g>""")

        # Spark Metrics
        metrics = data.get("metrics", [
            {"val": "0%", "label": "CLOUD API", "color": "#0284c7"},
            {"val": "<150ms", "label": "KÉSLELTETÉS", "color": "#059669"},
            {"val": "4 Nap", "label": "DEMÓIG", "color": "#d97706"}
        ])
        svg.append("""    <!-- Key Contract Parameters -->
    <g transform="translate(24, 506)">
      <text x="0" y="10" font-size="10" font-weight="800" fill="#94a3b8" letter-spacing="0.8">FŐBB PARAMÉTEREK</text>""")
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
        v_tag = escape_xml(data.get("vault_tag", "#client-confidential #audit-vault"))
        svg.append(f"""    <!-- Vault Indicator -->
    <g transform="translate(24, 608)">
      <rect width="306" height="38" rx="8" fill="#f0fdf4" stroke="#bbf7d0" stroke-width="1"/>
      <circle cx="20" cy="19" r="5" fill="#16a34a"/>
      <text x="34" y="23" font-size="11" font-weight="700" fill="#15803d">Szerződéses Adatvédelem</text>
      <text x="292" y="23" font-size="10.5" font-weight="800" fill="#0284c7" text-anchor="end">{v_tag}</text>
    </g>
  </g>""")

        # 3. Island 1: Client Non-Negotiables & Strict Constraints (Coral/Rose: x=452, y=70, w=430, h=314)
        constr = data.get("constraints", {})
        c_title = escape_xml(constr.get("title", "ADATVÉDELMI PIROS VONALAK & KÖVETELMÉNYEK"))
        c_badge = escape_xml(constr.get("badge", "SZIGORÚ"))
        c_cards = constr.get("cards", [])

        svg.append(f"""  <!-- CLIENT NON-NEGOTIABLES ISLAND -->
  <g transform="translate(452, 70)" filter="url(#softCardShadow)">
    <rect width="430" height="314" rx="20" fill="#ffffff" stroke="#fecdd3" stroke-width="1.5"/>
    <path d="M 0 20 Q 0 0 20 0 L 410 0 Q 430 0 430 20 L 430 8 L 0 8 Z" fill="url(#coralBarGrad)"/>

    <g transform="translate(24, 20)">
      <circle cx="14" cy="14" r="14" fill="#ffe4e6"/>
      <text x="14" y="19" font-size="14" font-weight="900" text-anchor="middle">🛑</text>
      <text x="38" y="19" font-size="13" font-weight="900" fill="#9f1239" letter-spacing="0.3">{c_title}</text>
      <rect x="312" y="3" width="70" height="22" rx="6" fill="#ffe4e6"/>
      <text x="347" y="17" font-size="10" font-weight="800" fill="#be123c" text-anchor="middle">{c_badge}</text>
    </g>""")

        y_c = 60
        for card in c_cards[:2]:
            icon = card.get("icon", "🚫")
            ctit = escape_xml(card.get("title", ""))
            cpill = escape_xml(card.get("pill", ""))
            csub = escape_xml(card.get("sub", ""))
            cdets = card.get("details", [])
            svg.append(f"""    <g transform="translate(20, {y_c})">
      <rect width="390" height="110" rx="12" fill="#fff1f2" stroke="#fecdd3" stroke-width="1"/>
      <rect x="14" y="14" width="30" height="30" rx="8" fill="#ffe4e6"/>
      <text x="29" y="34" font-size="15" font-weight="900" text-anchor="middle">{icon}</text>
      <text x="54" y="27" font-size="13.5" font-weight="800" fill="#0f172a">{ctit}</text>
      <rect x="250" y="14" width="126" height="20" rx="6" fill="#fecdd3"/>
      <text x="313" y="27" font-size="9" font-weight="800" fill="#9f1239" text-anchor="middle">{cpill}</text>
      <text x="54" y="47" font-size="11.5" font-weight="700" fill="#be123c">{csub}</text>
      <text x="54" y="66" font-size="11.5" font-weight="500" fill="#475569">{escape_xml(cdets[0] if len(cdets)>0 else '')}</text>
      <text x="54" y="84" font-size="11.5" font-weight="500" fill="#475569">{escape_xml(cdets[1] if len(cdets)>1 else '')}</text>
    </g>""")
            y_c += 124
        svg.append("  </g>")

        # 4. Island 2: Decision Consensus & Architecture (Cyan/Emerald: x=452, y=414, w=430, h=324)
        pipe = data.get("pipeline", {})
        p_title = escape_xml(pipe.get("title", "DÖNTÉSI KONSZENZUS & ARCHITEKTÚRA"))
        p_badge = escape_xml(pipe.get("badge", "4 LÉPÉS"))
        p_steps = pipe.get("steps", [])

        svg.append(f"""  <!-- DECISION CONSENSUS & ARCHITECTURE ISLAND -->
  <g transform="translate(452, 414)" filter="url(#softCardShadow)">
    <rect width="430" height="324" rx="20" fill="#ffffff" stroke="#bae6fd" stroke-width="1.5"/>
    <path d="M 0 20 Q 0 0 20 0 L 410 0 Q 430 0 430 20 L 430 8 L 0 8 Z" fill="url(#cyanBarGrad)"/>

    <g transform="translate(24, 20)">
      <circle cx="14" cy="14" r="14" fill="#e0f2fe"/>
      <text x="14" y="19" font-size="14" font-weight="900" text-anchor="middle">🤝</text>
      <text x="38" y="19" font-size="13" font-weight="900" fill="#0369a1" letter-spacing="0.3">{p_title}</text>
      <rect x="292" y="3" width="90" height="22" rx="6" fill="#e0f2fe"/>
      <text x="337" y="17" font-size="10" font-weight="800" fill="#0284c7" text-anchor="middle">{p_badge}</text>
    </g>""")

        y_s = 54
        for s in p_steps[:4]:
            num = escape_xml(s.get("num", "1"))
            stit = escape_xml(s.get("title", ""))
            sdesc = escape_xml(s.get("desc", ""))
            is_final = s.get("is_final", False)

            card_bg = "#ecfdf5" if is_final else "#f0f9ff"
            card_stroke = "#a7f3d0" if is_final else "#bae6fd"
            c_fill = "#16a34a" if is_final else "#0284c7"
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
                svg.append(f'    <path d="M 215 {y_s+54} L 215 {y_s+64}" stroke="#0284c7" stroke-width="2" stroke-dasharray="2,2"/>')
            y_s += 64
        svg.append("  </g>")

        # 5. Island 3: Deliverables Roadmap (Amber/Gold: x=912, y=70, w=320, h=668)
        road = data.get("roadmap", {})
        r_title = escape_xml(road.get("title", "SZÁLLÍTÁSI ÜTEMTERV & FELELŐSÖK"))
        r_sec = escape_xml(road.get("section", "ÜTEMTERV & SZÁLLÍTANDÓK"))
        r_items = road.get("items", [])
        r_foot = escape_xml(road.get("footer_badge", "Minden fél által jóváhagyva ✓"))

        svg.append(f"""  <!-- DELIVERABLES ROADMAP ISLAND -->
  <g transform="translate(912, 70)" filter="url(#softCardShadow)">
    <rect width="320" height="668" rx="20" fill="#ffffff" stroke="#fde68a" stroke-width="1.5"/>
    <path d="M 0 20 Q 0 0 20 0 L 300 0 Q 320 0 320 20 L 320 8 L 0 8 Z" fill="url(#amberBarGrad)"/>

    <g transform="translate(20, 20)">
      <circle cx="14" cy="14" r="14" fill="#fef3c7"/>
      <text x="14" y="19" font-size="14" font-weight="900" text-anchor="middle">🎯</text>
      <text x="38" y="19" font-size="12.5" font-weight="900" fill="#92400e" letter-spacing="0.3">{r_title}</text>
    </g>

    <g transform="translate(20, 62)">
      <text x="0" y="10" font-size="10" font-weight="800" fill="#b45309" letter-spacing="0.8">{r_sec}</text>
    </g>""")

        y_t = 84
        for it in r_items[:3]:
            owner = escape_xml(it.get("owner", ""))
            av = escape_xml(it.get("avatar", "P"))
            pill = escape_xml(it.get("pill", ""))
            it_tit = escape_xml(it.get("title", ""))
            it_lines = it.get("desc_lines", [])
            dl = escape_xml(it.get("deadline", ""))

            # Styling based on priority
            if pill in ["KRITIKUS", "CRITICAL", "BLOCKED"]:
                acc_bar = "#e11d48"
                av_bg = "#e11d48"
                pill_bg = "#ffe4e6"
                pill_text = "#be123c"
            elif pill in ["DÖNTÉS", "FINAL", "PILOT", "SIGN-OFF"]:
                acc_bar = "#16a34a"
                av_bg = "#16a34a"
                pill_bg = "#dcfce7"
                pill_text = "#15803d"
            else:
                acc_bar = "#0284c7"
                av_bg = "#0284c7"
                pill_bg = "#e0f2fe"
                pill_text = "#0369a1"

            svg.append(f"""    <g transform="translate(18, {y_t})">
      <rect width="284" height="154" rx="12" fill="#fffbeb" stroke="#fef3c7" stroke-width="1.5"/>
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
        <rect width="252" height="28" rx="6" fill="#ffffff" stroke="#fde68a" stroke-width="1"/>
        <text x="12" y="18" font-size="11" font-weight="800" fill="#b45309">{dl}</text>
      </g>
    </g>""")
            if y_t < 400:
                svg.append(f'    <path d="M 160 {y_t+154} L 160 {y_t+172}" stroke="#d97706" stroke-width="2" stroke-dasharray="3,3"/>')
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
