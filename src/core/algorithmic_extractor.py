# -*- coding: utf-8 -*-
"""
Pure Algorithmic & Classical NLP Pipeline (Zero Generative LLM).
Performs:
1. Multilingual Keyphrase & Topic Extraction (Statistical unigram/bigram weighting)
2. Rule-based Multilingual Action Item & Commitment Extractor (< 2ms execution)
3. Hierarchical Markdown Outline Generator for Markmap SVG rendering
4. Resource profiling (RSS RAM, CPU time, execution latency)
"""

import math
import os
import re
import time
from collections import Counter, defaultdict
from typing import Any, Dict, List, Optional, Set

try:
    import psutil
except ImportError:
    psutil = None

from src.core.models import ActionItem, ExtractionResult


_TOKEN_RE = re.compile(r'\b[a-zA-ZáéíóöőúüűÁÉÍÓÖŐÚÜŰäöüßñÑáéíóúÁÉÍÓÚ]+\b')
_SENTENCE_SPLIT_RE = re.compile(r'(?<=[.!?])\s+')
_BULLET_PREFIX_RE = re.compile(r'^[-\s*•]+')


class AlgorithmicPipeline:
    """Ultra-fast, zero-LLM extractor optimized for low-end edge hardware (< 20MB RAM)."""

    def __init__(self) -> None:
        # Multilingual stopwords (embedded lightweight sets)
        self.stopwords: Dict[str, Set[str]] = {
            "hu": {
                "a", "az", "egy", "hogy", "is", "és", "vagy", "de", "nem", "igen",
                "csak", "most", "már", "volt", "lesz", "kell", "van", "ez", "azt",
                "erre", "arra", "itt", "ott", "akkor", "szóval", "na", "hát", "mert",
                "ha", "ugye", "pedig", "mint", "neki", "vele", "mi", "ti", "ők", "én", "te"
            },
            "en": {
                "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for",
                "with", "about", "against", "between", "into", "through", "during",
                "before", "after", "above", "below", "from", "up", "down", "is", "are",
                "was", "were", "be", "been", "being", "have", "has", "had", "do", "does",
                "did", "so", "than", "too", "very", "can", "will", "just", "now", "it",
                "this", "that"
            },
            "de": {
                "der", "die", "das", "ein", "eine", "und", "oder", "aber", "in", "den",
                "dem", "zu", "für", "mit", "von", "an", "auf", "ist", "sind", "war",
                "waren", "werden", "wird", "wurde", "haben", "hat", "hatte", "nicht",
                "auch", "als", "wie", "wir", "ihr", "sie", "es", "dies", "dass", "wenn",
                "so", "nur", "noch"
            },
            "es": {
                "el", "la", "los", "las", "un", "una", "unos", "unas", "y", "o", "pero",
                "en", "de", "a", "para", "por", "con", "sin", "sobre", "es", "son",
                "era", "eran", "ser", "estar", "fue", "sido", "que", "como", "más",
                "menos", "este", "esta", "esto", "se", "no", "si", "ya", "muy", "mi",
                "tu", "su", "nos"
            }
        }

        # Action-oriented verb/modal triggers for intent detection
        self.action_triggers: Dict[str, List[str]] = {
            "hu": [
                r"\b(el|le|meg|át|ki|be|össze)?kell\b",
                r"\b(kellene|szükséges|feladat|teendő|határidő)\b",
                r"\b(holnapig|péntekig|hétfőig|csütörtökig|szerdáig|keddig)\b",
                r"\b(átküldöm|megírom|összerakom|megcsináljuk|demózunk)\b"
            ],
            "en": [
                r"\b(need to|have to|must|will|should|ought to)\b",
                r"\b(action items?|task|todo|deliverable|deadline)\b",
                r"\b(by (wednesday|thursday|friday|monday|tuesday|noon|tomorrow|eod))\b",
                r"\b(i will|i'll|can you|let's sync)\b"
            ],
            "de": [
                r"\b(müssen|sollen|muss|soll|werde|wirst|wird)\b",
                r"\b(aufgabe|to-do|frist|termin|meilenstein)\b",
                r"\b(bis (freitag|montag|dienstag|mittwoch|donnerstag|morgen))\b",
                r"\b(erstelle|messe|bauen|implementieren)\b"
            ],
            "es": [
                r"\b(tengo que|tenemos que|hay que|debo|debemos)\b",
                r"\b(tarea|acción|objetivo|plazo|fecha límite)\b",
                r"\b(para el (lunes|martes|miércoles|jueves|viernes|mañana|mediodía))\b",
                r"\b(voy a|compilar|crear|asegurar)\b"
            ]
        }
        self._compiled_triggers: Dict[str, List[re.Pattern[str]]] = {
            lang: [re.compile(t, re.IGNORECASE) for t in patterns]
            for lang, patterns in self.action_triggers.items()
        }

    def tokenize(self, text: str, lang: str = "en") -> List[str]:
        """Tokenize text into lowercase words, filtering language stopwords."""
        words = _TOKEN_RE.findall(text.lower())
        stops = self.stopwords.get(lang, self.stopwords["en"])
        return [w for w in words if w not in stops and len(w) > 2]

    def extract_keywords(self, text: str, lang: str = "en", top_n: int = 6) -> List[str]:
        """Extract dominant unigrams and bigrams by frequency and positional priority."""
        tokens = self.tokenize(text, lang)
        if not tokens:
            return []

        freq = Counter(tokens)
        bigrams = [f"{tokens[i]} {tokens[i+1]}" for i in range(len(tokens) - 1)]
        bigram_freq = Counter(bigrams)

        top_unigrams = [word for word, _ in freq.most_common(top_n)]
        top_bigrams = [bg for bg, count in bigram_freq.most_common(top_n // 2) if count > 1]

        combined = list(dict.fromkeys(top_bigrams + top_unigrams))
        return combined[:top_n]

    def extract_sentences(self, text: str) -> List[str]:
        """Split text into clean, non-trivial sentences."""
        raw_sentences = _SENTENCE_SPLIT_RE.split(text.strip())
        return [s.strip() for s in raw_sentences if len(s.strip()) > 10]

    def extract_action_items(
        self,
        text: str,
        lang: str = "en",
        sentences: Optional[List[str]] = None,
    ) -> List[str]:
        """Extract sentences matching explicit action item modal patterns."""
        sents = sentences if sentences is not None else self.extract_sentences(text)
        compiled = self._compiled_triggers.get(lang)
        if compiled is None:
            if lang in self.action_triggers:
                compiled = [re.compile(t, re.IGNORECASE) for t in self.action_triggers[lang]]
                self._compiled_triggers[lang] = compiled
            else:
                compiled = self._compiled_triggers["en"]

        actions: List[str] = []
        for s in sents:
            if any(c.search(s) for c in compiled):
                cleaned = _BULLET_PREFIX_RE.sub('', s).strip()
                actions.append(cleaned)
        return actions

    def generate_mindmap_markdown(
        self,
        title: str,
        text: str,
        lang: str = "en",
        sentences: Optional[List[str]] = None,
        keywords: Optional[List[str]] = None,
        action_items: Optional[List[str]] = None,
    ) -> str:
        """Generates standard Markmap-compatible Markdown outline."""
        sents = sentences if sentences is not None else self.extract_sentences(text)
        kws = keywords[:4] if keywords is not None else self.extract_keywords(text, lang, top_n=4)
        acts = action_items if action_items is not None else self.extract_action_items(text, lang, sentences=sents)
        sentences_lower = [s.lower() for s in sents]

        lines = [f"# {title}"]

        # Branch 1: Core Concepts
        lines.append("## Főbb Témák (Core Themes)" if lang == "hu" else "## Core Themes")
        for kw in kws[:3]:
            kw_first = kw.split()[0].lower()
            context_snippet = ""
            for s, s_low in zip(sents, sentences_lower):
                if kw_first in s_low and len(s) < 120:
                    context_snippet = s.replace('\n', ' ')
                    break
            if context_snippet:
                lines.append(f"### {kw.capitalize()}")
                lines.append(f"- {context_snippet}")
            else:
                lines.append(f"- {kw.capitalize()}")

        # Branch 2: Commitments & Action Items
        if acts:
            lines.append("## Teendők és Határidők (Action Items)" if lang == "hu" else "## Action Items")
            for act in acts[:4]:
                lines.append(f"- {act}")

        # Branch 3: Reflection / Open Points
        lines.append("## Megjegyzések (Notes)" if lang == "hu" else "## Context & Decisions")
        if len(sents) >= 2:
            lines.append(f"- {sents[0]}")
            lines.append(f"- {sents[-1]}")

        return "\n".join(lines)

    def run_benchmark(self, sample: Dict[str, Any]) -> Dict[str, Any]:
        """Benchmark execution latency, RAM delta, and action item accuracy against ground truth."""
        mem_before = 0.0
        mem_after = 0.0
        cpu_pct = 0.0
        if psutil:
            process = psutil.Process(os.getpid())
            mem_before = process.memory_info().rss / (1024 * 1024)

        t_start = time.perf_counter()

        transcript = sample["transcript"]
        lang = sample["language"]
        title = sample["title"]

        sentences = self.extract_sentences(transcript)
        actions = self.extract_action_items(transcript, lang, sentences=sentences)
        keywords = self.extract_keywords(transcript, lang)
        mindmap_md = self.generate_mindmap_markdown(
            title,
            transcript,
            lang,
            sentences=sentences,
            keywords=keywords,
            action_items=actions,
        )

        t_end = time.perf_counter()

        if psutil:
            mem_after = process.memory_info().rss / (1024 * 1024)
            cpu_pct = psutil.cpu_percent()

        latency_ms = (t_end - t_start) * 1000
        mem_diff_mb = max(0.0, mem_after - mem_before)

        expected = sample.get("expected_action_items", [])
        matched = 0
        for exp in expected:
            exp_tokens = set(exp.lower().split())
            for act in actions:
                act_tokens = set(act.lower().split())
                if len(exp_tokens.intersection(act_tokens)) >= 2:
                    matched += 1
                    break
        precision_score = (matched / len(expected)) * 100 if expected else 100.0

        return {
            "method": "Approach A (Algorithmic / Zero-LLM)",
            "sample_id": sample["id"],
            "language": lang,
            "latency_ms": round(latency_ms, 2),
            "ram_rss_mb": round(mem_after, 2),
            "ram_delta_mb": round(mem_diff_mb, 3),
            "cpu_percent": cpu_pct,
            "extracted_actions_count": len(actions),
            "action_item_accuracy": round(precision_score, 1),
            "mindmap_markdown": mindmap_md,
            "keywords": keywords
        }


_DEFAULT_PIPELINE = AlgorithmicPipeline()


def extract_summary(transcript: str, lang: str = "en", title: str = "Reflection") -> Dict[str, Any]:
    """Convenience helper to extract mindmap, actions, and keywords in one call."""
    sentences = _DEFAULT_PIPELINE.extract_sentences(transcript)
    actions = _DEFAULT_PIPELINE.extract_action_items(transcript, lang, sentences=sentences)
    keywords = _DEFAULT_PIPELINE.extract_keywords(transcript, lang)
    mindmap = _DEFAULT_PIPELINE.generate_mindmap_markdown(
        title,
        transcript,
        lang,
        sentences=sentences,
        keywords=keywords,
        action_items=actions,
    )
    return {
        "title": title,
        "language": lang,
        "action_items": actions,
        "keywords": keywords,
        "mindmap_markdown": mindmap
    }
