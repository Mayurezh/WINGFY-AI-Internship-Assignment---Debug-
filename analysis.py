"""Simple, safe document analysis utilities for local/mock mode.

This module provides deterministic, non-actionable analysis derived from
document text. It's intended for demos and testing and explicitly does NOT
provide financial advice.
"""
import re
from typing import Dict, Any


def _top_sentences(text: str, n: int = 3) -> str:
    # Split into sentences naively and return top n by length
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
    sentences.sort(key=lambda s: -len(s))
    return " ".join(sentences[:n])


def _find_numbers(text: str):
    # Find currency amounts and percentages
    numbers = re.findall(r"\$?\d{1,3}(?:[\,\d]*)(?:\.\d+)?%?", text)
    percents = [n for n in numbers if n.endswith('%')]
    amounts = [n for n in numbers if not n.endswith('%')]
    return {'amounts': amounts[:5], 'percentages': percents[:5]}


def analyze_document_text(text: str, query: str = "") -> Dict[str, Any]:
    """Return a safe, structured analysis of document text.

    The output is intentionally high-level and non-actionable. It includes a
    short summary, detected numeric signals, a neutral "recommendations"
    section describing what to review next (not giving investment advice),
    a heuristic risk note, and general market insights derived from keywords.
    """
    if not text or text.strip() == "":
        text = "(No readable document content available)"

    summary = _top_sentences(text, n=3)
    numbers = _find_numbers(text)

    # Heuristic risk flag: presence of 'loss' or many negative-sounding words
    risk_score = "low"
    lowered = text.lower()
    if "loss" in lowered or "decline" in lowered or "decrease" in lowered:
        risk_score = "elevated"
    if any(p in lowered for p in ["bankruptcy", "default", "liabilities exceed"]):
        risk_score = "high"

    # Market insights: keyword scanning
    insights = []
    if "revenue" in lowered or "sales" in lowered:
        insights.append("Document discusses top-line revenue or sales figures.")
    if "profit" in lowered or "net income" in lowered:
        insights.append("Profitability metrics are referenced; review margins.")
    if "cash" in lowered or "cash flow" in lowered:
        insights.append("Cash flow or liquidity topics are present.")
    if not insights:
        insights.append("No prominent market signals detected; consider manual review.")

    # Recommendations — non-prescriptive, educational
    recommendations = []
    recommendations.append("Review the revenue and margin trends across periods mentioned in the document.")
    if numbers['percentages']:
        recommendations.append("Investigate the context around the reported percentage changes: " + ", ".join(numbers['percentages']))
    if numbers['amounts']:
        recommendations.append("Verify the major reported amounts and check notes for one-time items: " + ", ".join(numbers['amounts']))
    recommendations.append("For any actionable decisions, consult a licensed financial professional. This output is for informational/demo purposes only.")

    return {
        'summary': summary,
        'detected_numbers': numbers,
        'risk_assessment': {
            'level': risk_score,
            'note': 'This is a heuristic, non-definitive assessment.'
        },
        'recommendations': recommendations,
        'market_insights': insights,
        'disclaimer': 'Not financial advice. For demo/testing only.'
    }
