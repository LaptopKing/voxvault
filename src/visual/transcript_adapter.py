# -*- coding: utf-8 -*-
"""
Transcript-to-Bento Infographic Adapter for VoxVault.
Transforms any raw spoken transcript (HU, EN, DE, ES) into structured data
ready for all four Bright Bento templates using the zero-LLM AlgorithmicPipeline (< 2ms).
"""

import re
import textwrap
import time
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

from src.core.algorithmic_extractor import AlgorithmicPipeline
from src.core.models import ActionItem, Note
from src.visual.templates import TemplateEngine, TemplateFactory

_SPEAKER_LABEL_RE = re.compile(r"(?:^|[.!?]\s+|\n)([A-ZÁÉÍÓÖŐÚÜŰÄÖÜÑ][a-zA-Záéíóöőúüűäöüßñ]{1,20})\s*:")
_LEADING_OWNER_RE = re.compile(r"^([A-ZÁÉÍÓÖŐÚÜŰÄÖÜÑ][a-zA-Záéíóöőúüűäöüßñ]{1,20})(?:,|:|\s+(?:can you|please|will|must|should|muss|soll|debe))\b")
_DEADLINE_RE = re.compile(
    r"\b("
    r"by\s+(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|tomorrow|today|noon|eod|end of day)(?:\s+(?:morning|afternoon|noon|\d{1,2}(?::\d{2})?\s*(?:am|pm)?))?"
    r"|before\s+(?:noon|tomorrow|friday|monday|eod)"
    r"|(?:tomorrow|today|tonight|holnapig|holnap|péntekig|hétfőig|keddig|szerdáig|csütörtökig)"
    r"|bis\s+(?:montag|dienstag|mittwoch|donnerstag|freitag|morgen)"
    r"|para\s+el\s+(?:lunes|martes|miércoles|jueves|viernes|mañana)"
    r"|antes\s+del\s+(?:mediodía|lunes|martes|miércoles|jueves|viernes)"
    r")\b",
    re.IGNORECASE,
)
_URGENT_RE = re.compile(
    r"\b(urgent|critical|audit|today|tomorrow|noon|eod|péntekig|holnap|azonnal|kritisch|sofort|urgente|hoy|mañana)\b",
    re.IGNORECASE,
)
_CONSTRAINT_RE = re.compile(
    r"\b(must|never|cannot|can't|only|zero|offline|local|privacy|gdpr|dsgvo|audit|memory|ram|battery|limit|tilos|nem szabad|helyi|lokál|darf nicht|nicht|privacidad|sin internet)\b",
    re.IGNORECASE,
)

_PARTICIPANT_COLORS = ["#3b82f6", "#10b981", "#f59e0b", "#7c3aed"]
_DEFAULT_PIPELINE = AlgorithmicPipeline()


def _wrap_lines(text: str, width: int = 44, max_lines: int = 2) -> List[str]:
    """Wrap text cleanly into at most max_lines lines without overflowing SVG cards."""
    cleaned = " ".join((text or "").split())
    if not cleaned:
        return [""]
    wrapped = textwrap.wrap(cleaned, width=width, break_long_words=True, break_on_hyphens=False)
    if len(wrapped) <= max_lines:
        return wrapped
    kept = wrapped[:max_lines]
    tail = kept[-1]
    kept[-1] = (tail[: max(1, width - 1)].rstrip() + "…") if len(tail) >= width else (tail.rstrip() + "…")
    return kept


def _initials(name: str) -> str:
    """Return 1-2 uppercase initials for an avatar circle."""
    parts = [p for p in name.strip().split() if p]
    if not parts:
        return "S"
    if len(parts) == 1:
        return parts[0][:1].upper()
    return (parts[0][0] + parts[1][0]).upper()


_NON_SPEAKER_LABELS = {
    "http", "https", "note", "todo", "first", "second", "third",
    "primero", "segundo", "tercero", "először", "másodszor", "harmadszor",
    "blocker", "risk", "goal", "action", "update", "decision", "summary",
    "result", "next", "status", "issue", "problem", "focus", "deadline",
    "velocity", "owner", "priority", "question", "answer", "topic",
    "strength", "growth", "milestone", "deliverable", "task", "item",
    "step", "phase", "option", "verdict", "warning", "error", "info",
    "feladat", "határidő", "cél", "kockázat", "aufgabe", "frist", "ziel",
    "tarea", "objetivo", "plazo",
}


def _detect_participants(text: str, lang: str) -> Tuple[List[Dict[str, str]], bool]:
    """Extract unique Speaker: labels from transcript text."""
    seen: List[str] = []
    for match in _SPEAKER_LABEL_RE.finditer(text or ""):
        name = match.group(1).strip()
        if name.lower() in _NON_SPEAKER_LABELS:
            continue
        if name not in seen:
            seen.append(name)

    if len(seen) >= 2:
        participants = [
            {
                "name": name,
                "note": "Contributor • Live Transcript",
                "avatar": _initials(name),
                "color": _PARTICIPANT_COLORS[idx % len(_PARTICIPANT_COLORS)],
            }
            for idx, name in enumerate(seen[:4])
        ]
        return participants, False

    solo_name = seen[0] if seen else {
        "hu": "Szóló Beszélő",
        "de": "Einzelsprecher",
        "es": "Voz Principal",
    }.get(lang, "Speaker")
    return (
        [
            {
                "name": solo_name,
                "note": "Voice Reflection • 100% On-Device",
                "avatar": _initials(solo_name),
                "color": _PARTICIPANT_COLORS[0],
            }
        ],
        True,
    )


def _parse_action_item(sentence: str, lang: str, fallback_owner: str) -> Dict[str, Any]:
    """Extract owner, deadline, and priority metadata from an action sentence."""
    cleaned = sentence.strip()
    owner = fallback_owner
    owner_match = _LEADING_OWNER_RE.match(cleaned)
    if owner_match:
        candidate = owner_match.group(1).strip()
        if candidate.lower() not in ("we", "let", "first", "second", "third", "the", "this", "that", "please", "also", "then"):
            owner = candidate

    dl_match = _DEADLINE_RE.search(cleaned)
    deadline = dl_match.group(1).strip() if dl_match else {
        "hu": "Következő lépés",
        "de": "Nächster Schritt",
        "es": "Próximo paso",
    }.get(lang, "Upcoming")

    priority = "CRITICAL" if _URGENT_RE.search(cleaned) else "NORMAL"
    return {
        "text": cleaned,
        "owner": owner,
        "deadline": deadline,
        "priority": priority,
    }


def _category_for_lang(lang: str, monologue: bool) -> str:
    if monologue:
        return {
            "hu": "HANGOS GONDOLKODÁS • SZÓLÓ",
            "de": "LAUTES DENKEN • SOLO",
            "es": "REFLEXIÓN EN VOZ ALTA",
        }.get(lang, "SOLO REFLECTION • VOICE NOTE")
    return {
        "hu": "MEGBESZÉLÉS • KÖVETELMÉNYEK",
        "de": "BESPRECHUNG • ZUSAMMENFASSUNG",
        "es": "REUNIÓN • ACCIONES CLAVE",
    }.get(lang, "LIVE TRANSCRIPT • SYNTHESIS")


def build_infographic_data(
    text: str,
    title: str = "Spoken Reflection",
    lang: str = "en",
    category: Optional[str] = None,
    duration: str = "Live",
) -> Dict[str, Any]:
    """Build a complete Bright Bento template payload dictionary from raw transcript text."""
    clean_text = (text or "").strip()
    clean_title = (title or "Spoken Reflection").strip()
    lang_code = lang if lang in ("hu", "en", "de", "es") else "en"

    sentences = _DEFAULT_PIPELINE.extract_sentences(clean_text)
    if not sentences and clean_text:
        sentences = [clean_text]
    keywords = _DEFAULT_PIPELINE.extract_keywords(clean_text, lang_code, top_n=6)
    action_sentences = _DEFAULT_PIPELINE.extract_action_items(clean_text, lang_code, sentences=sentences)

    participants, explicit_monologue = _detect_participants(clean_text, lang_code)
    has_explicit_speakers = ":" in clean_text and any(
        p["name"] not in ("Speaker", "Szóló Beszélő", "Einzelsprecher", "Voz Principal") for p in participants
    )
    monologue = explicit_monologue and has_explicit_speakers
    speaker_count = len(participants) if has_explicit_speakers else 0
    fallback_owner = participants[0]["name"] if participants else "Team"
    parsed_actions = [_parse_action_item(s, lang_code, fallback_owner) for s in action_sentences]

    word_count = len(clean_text.split())
    date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    resolved_category = category or _category_for_lang(lang_code, monologue)

    kw_subtitle = " • ".join(k.capitalize() for k in keywords[:3]) if keywords else "On-Device Synthesis"
    desc_source = sentences[0] if sentences else clean_text or "Structured local synthesis"

    thesis_sentence = sentences[0] if sentences else desc_source
    thesis_body_source = " ".join(sentences[1:3]) if len(sentences) > 1 else thesis_sentence
    thesis_title = _wrap_lines(thesis_sentence, width=28, max_lines=1)[0]

    # Constraints / guardrails cards (2 cards max in templates)
    constraint_sents = [s for s in sentences if _CONSTRAINT_RE.search(s)]
    card_sources = constraint_sents[:2]
    if len(card_sources) < 2:
        for kw in keywords:
            if len(card_sources) >= 2:
                break
            match_sent = next((s for s in sentences if kw.split()[0] in s.lower() and s not in card_sources), None)
            if match_sent:
                card_sources.append(match_sent)
    if not card_sources:
        card_sources = [desc_source]

    constraint_cards = []
    for idx, src in enumerate(card_sources[:2]):
        label = keywords[idx].capitalize() if idx < len(keywords) else f"Point {idx + 1}"
        details = _wrap_lines(src, width=42, max_lines=2)
        constraint_cards.append({
            "icon": "🛡️" if idx == 0 else "⚡",
            "title": _wrap_lines(label, width=24, max_lines=1)[0],
            "pill": "LOCAL" if idx == 0 else "KEY THEME",
            "sub": _wrap_lines(src, width=40, max_lines=1)[0],
            "details": details,
        })

    # Pipeline steps (up to 4)
    step_sources = sentences[:4] if sentences else [desc_source]
    pipeline_steps = []
    for idx, s in enumerate(step_sources[:4]):
        is_last = idx == len(step_sources[:4]) - 1
        step_title = keywords[idx].capitalize() if idx < len(keywords) else f"Step {idx + 1}"
        pipeline_steps.append({
            "num": "✓" if is_last else str(idx + 1),
            "title": _wrap_lines(step_title, width=28, max_lines=1)[0],
            "desc": _wrap_lines(s, width=44, max_lines=1)[0],
            "is_final": is_last,
        })

    # Trade-off rows for LoudThinkingTemplate (3 rows)
    tradeoff_colors = ["#16a34a", "#0284c7", "#7c3aed"]
    tradeoff_rows = []
    for idx in range(3):
        dim = keywords[idx].capitalize() if idx < len(keywords) else ["Privacy", "Latency", "Memory"][idx]
        opt_a = (
            _wrap_lines(action_sentences[idx], width=30, max_lines=1)[0]
            if idx < len(action_sentences)
            else "100% On-Device (<2ms)"
        )
        opt_b = ["Cloud API Dependency", "Heavy 7B Background LLM", "Unstructured Raw Audio"][idx]
        tradeoff_rows.append({
            "dim": dim,
            "opt_a": opt_a,
            "opt_b": opt_b,
            "verdict": "✓ Selected",
            "color": tradeoff_colors[idx],
        })

    # Roadmap cards (up to 3 action items)
    roadmap_items = []
    roadmap_sources = parsed_actions[:3]
    if not roadmap_sources and sentences:
        roadmap_sources = [
            {
                "text": sentences[-1],
                "owner": fallback_owner,
                "deadline": "Review",
                "priority": "NORMAL",
            }
        ]
    for item in roadmap_sources:
        owner = str(item["owner"])
        roadmap_items.append({
            "owner": owner.upper()[:22],
            "avatar": _initials(owner),
            "pill": "CRITICAL" if item["priority"] == "CRITICAL" else "ACTION",
            "title": _wrap_lines(item["text"], width=28, max_lines=1)[0],
            "desc_lines": _wrap_lines(item["text"], width=36, max_lines=2),
            "deadline": f"📅 {item['deadline']}",
        })

    tag_slugs = " ".join(f"#{k.replace(' ', '-')}" for k in keywords[:2]) or "#voxvault #on-device"

    return {
        "title": clean_title,
        "subtitle": _wrap_lines(kw_subtitle, width=42, max_lines=1)[0],
        "category": resolved_category,
        "duration": duration,
        "date": date_str,
        "language": lang_code,
        "vault_label": "VoxVault Local",
        "vault_tag": tag_slugs,
        "text": clean_text,
        "keywords": keywords,
        "participants": participants,
        "speaker_count": speaker_count,
        "monologue": monologue,
        "speaker_note": f"🎙️ {len(participants)} Speaker(s) • {word_count} words • {lang_code.upper()}",
        "desc_lines": _wrap_lines(desc_source, width=42, max_lines=2),
        "thesis": {
            "tag": "CORE SUMMARY",
            "title": thesis_title,
            "body_lines": _wrap_lines(thesis_body_source, width=38, max_lines=3),
            "conclusion": f"➔ {len(parsed_actions)} action item(s) • 0% cloud",
        },
        "metrics": [
            {"val": str(word_count), "label": "WORDS", "color": "#0284c7"},
            {"val": str(len(parsed_actions)), "label": "ACTIONS", "color": "#d97706"},
            {"val": "100%", "label": "LOCAL", "color": "#059669"},
        ],
        "constraints": {
            "title": "KEY CONSTRAINTS & SIGNALS",
            "badge": f"{len(constraint_cards)} ITEMS",
            "cards": constraint_cards,
        },
        "pipeline": {
            "title": "EXTRACTED FLOW & TOPICS",
            "badge": f"{len(pipeline_steps)} STEPS",
            "steps": pipeline_steps,
        },
        "tradeoff_rows": tradeoff_rows,
        "roadmap": {
            "title": "ACTION ITEMS & OWNERS",
            "section": "NEXT STEPS",
            "footer_badge": f"{len(parsed_actions)} Extracted ✓",
            "items": roadmap_items,
        },
        "_parsed_actions": parsed_actions,
    }


def synthesize_from_text(
    text: str,
    title: str = "Spoken Reflection",
    lang: str = "en",
    template: str = "auto",
    category: Optional[str] = None,
    note_id: Optional[str] = None,
) -> Dict[str, Any]:
    """Run full zero-LLM extraction + Bright Bento SVG synthesis from raw transcript text."""
    t_start = time.perf_counter()
    clean_text = (text or "").strip()
    lang_code = lang if lang in ("hu", "en", "de", "es") else "en"

    data = build_infographic_data(clean_text, title=title, lang=lang_code, category=category)
    parsed_actions = data.pop("_parsed_actions", [])

    if not template or template.lower() in ("auto", "default"):
        chosen_template = TemplateFactory.detect_template(data)
    else:
        chosen_template = template.lower().strip()
        # Validate alias / canonical name via TemplateFactory
        chosen_template = TemplateFactory.get_template(chosen_template).template_id

    svg = TemplateEngine.render(chosen_template, data)
    action_strs = [a["text"] for a in parsed_actions]
    mindmap_md = _DEFAULT_PIPELINE.generate_mindmap_markdown(
        data["title"],
        clean_text,
        lang_code,
        keywords=data["keywords"],
        action_items=action_strs,
    )
    latency_ms = round((time.perf_counter() - t_start) * 1000.0, 2)

    resolved_id = note_id or f"note-{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:6]}"
    note = Note(
        id=resolved_id,
        title=data["title"],
        language=lang_code,
        category=data["category"],
        transcript=clean_text,
        summary=data["thesis"]["title"],
        mindmap_markdown=mindmap_md,
        infographic_svg=svg,
        created_at=datetime.now(timezone.utc),
        action_items=[
            ActionItem(
                text=a["text"],
                owner=a["owner"],
                deadline=a["deadline"],
                priority=a["priority"],
            )
            for a in parsed_actions
        ],
        metadata={
            "template": chosen_template,
            "keywords": data["keywords"],
            "latency_ms": latency_ms,
        },
    )

    return {
        "note": note,
        "template": chosen_template,
        "latency_ms": latency_ms,
        "keywords": data["keywords"],
        "action_items": action_strs,
        "mindmap_markdown": mindmap_md,
        "svg": svg,
        "data": data,
    }
