import re
import math
import logging
from collections import Counter

logging.basicConfig(level=logging.DEBUG)

TRANSITIONS = [
    "moreover","additionally","furthermore","in conclusion","to conclude","in summary",
    "however","therefore","thus","overall","in today’s","in today's","in this article",
]
GENERIC_INTRO_PATTERNS = [
    r"\bin today[’']?s (fast[- ]paced )?world\b",
    r"\bnowadays\b",
    r"\bthere are many\b",
    r"\bthis article (will|aims to)\b",
    r"\bin this blog\b",
    r"\bwe will (discuss|explore)\b",
]
OPINION_MARKERS = [
    "honestly","personally","i think","i’d","i would","my pick","worth it","skip this",
    "fair warning","if you loved","this one","hits hard","comfort watch","works because",
]
TRUST_MARKERS = [
    "author","sources","updated","last updated","editor","reviewed","credits",
]

def _tokenize(text):
    return re.findall(r"[A-Za-z0-9']+", (text or "").lower())

def _clamp(x, lo=0.0, hi=1.0):
    return max(lo, min(hi, x))

def _ratio(a, b):
    return 0.0 if b <= 0 else a / b

def analyze(text, title="", meta_desc="", headings=None, links=None):
    text = text or ""
    words = _tokenize(text)
    wc = len(words)
    uniq = len(set(words))
    uniq_ratio = _ratio(uniq, wc)
    paras = [p.strip() for p in re.split(r"\n{2,}", text) if p.strip()]
    para_lens = [len(_tokenize(p)) for p in paras] if paras else []
    avg_para = _ratio(sum(para_lens), len(para_lens)) if para_lens else 0.0
    para_var = 0.0
    if len(para_lens) >= 2:
        m = avg_para
        para_var = sum((x - m) ** 2 for x in para_lens) / len(para_lens)
        para_var = math.sqrt(para_var) / (m + 1e-9)

    transitions_found = 0
    lower = text.lower()
    for t in TRANSITIONS:
        transitions_found += lower.count(t)
    trans_rate = _ratio(transitions_found, max(1, wc / 200.0))

    generic_intro = 0
    intro = " ".join(_tokenize(" ".join(paras[:1]) if paras else text[:300]))
    for pat in GENERIC_INTRO_PATTERNS:
        if re.search(pat, (intro or "").lower()):
            generic_intro = 1
            break

    opinion_hits = 0
    for m in OPINION_MARKERS:
        if m in lower:
            opinion_hits += 1
    trust_hits = 0
    for m in TRUST_MARKERS:
        if m in lower:
            trust_hits += 1

    headings = headings or []
    heading_score = _clamp(_ratio(len(headings), 8.0))
    depth_score = _clamp(_ratio(wc, 1200.0))
    readability_score = _clamp(0.6 * _clamp(uniq_ratio / 0.55) + 0.4 * _clamp(_ratio(avg_para, 120.0)))

    ai_risk = 0.0
    ai_risk += 0.35 * _clamp(trans_rate / 2.0)
    ai_risk += 0.25 * (1.0 if generic_intro else 0.0)
    ai_risk += 0.20 * _clamp(0.25 - uniq_ratio) / 0.25
    ai_risk += 0.20 * _clamp(0.20 - para_var) / 0.20
    ai_risk = _clamp(ai_risk)

    human_signals = 0.0
    human_signals += 0.55 * _clamp(_ratio(opinion_hits, 6.0))
    human_signals += 0.25 * _clamp(_ratio(len(paras), 10.0))
    human_signals += 0.20 * readability_score
    human_signals = _clamp(human_signals)

    trust_signals = _clamp(_ratio(trust_hits, 4.0))

    intent_match = 0.0
    title_tokens = set(_tokenize(title))
    body_top = Counter(words).most_common(30)
    body_top_set = set([w for w, _ in body_top])
    overlap = len(title_tokens.intersection(body_top_set))
    intent_match = _clamp(_ratio(overlap, max(1, len(title_tokens))) * 1.2)

    quality = (
        0.25 * intent_match +
        0.25 * human_signals +
        0.20 * (0.6 * depth_score + 0.4 * heading_score) +
        0.20 * (1.0 - ai_risk) +
        0.10 * trust_signals
    )
    score = int(round(_clamp(quality) * 100))

    risk = "Safe" if score >= 80 else ("Medium" if score >= 60 else "High")

    reasons = []
    if generic_intro:
        reasons.append("Generic intro detected")
    if trans_rate >= 2.0:
        reasons.append("Overuse of transitions")
    if uniq_ratio < 0.38:
        reasons.append("Low vocabulary variety")
    if wc < 600:
        reasons.append("Thin content")
    if opinion_hits == 0:
        reasons.append("Low POV / opinion")
    if trust_hits == 0:
        reasons.append("Low trust signals")

    suggestions = []
    if generic_intro:
        suggestions.append("Rewrite intro with a situation/emotion hook in first 120–150 words")
    if opinion_hits == 0:
        suggestions.append("Add 3–5 opinion/experience lines (who it's for, when to watch/use, why it works)")
    if wc < 800:
        suggestions.append("Add depth: specific examples, comparisons, or context; aim 900–1200 words")
    if trans_rate >= 2.0:
        suggestions.append("Remove repetitive connectors; vary sentence structure")
    if trust_hits == 0:
        suggestions.append("Add author/update/source cues where relevant")

    return {
        "score": score,
        "risk": risk,
        "metrics": {
            "wordCount": wc,
            "uniqueWordRatio": round(uniq_ratio, 3),
            "paragraphs": len(paras),
            "avgParagraphWords": int(round(avg_para)) if avg_para else 0,
            "aiRisk": round(ai_risk, 3),
            "opinionHits": opinion_hits,
            "trustHits": trust_hits,
            "intentMatch": round(intent_match, 3),
            "transitionRate": round(trans_rate, 3),
        },
        "reasons": reasons[:6],
        "suggestions": suggestions[:6],
    }
