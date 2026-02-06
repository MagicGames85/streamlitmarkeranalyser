# scoring.py
from __future__ import annotations

from typing import Dict, Any, List, Tuple


def compute_risk(
    events: List[str],
    market: Dict[str, Dict[str, Any]],
    headlines: List[str],
) -> Tuple[int, List[str]]:
    """
    Returns (score 0-100, reasons).
    Score is intentionally simple and biased toward "avoid trading" on obvious risk days.
    """
    score = 0
    reasons: List[str] = []

    # A) Macro events (0–60)
    high_count = len(events)
    if high_count >= 1:
        score += 40
        reasons.append(f"High-impact USD events today: {high_count}")
    if high_count >= 3:
        score += 20
        reasons.append("Multiple high-impact releases (cluster risk)")

    # B) Volatility risk (0–30)
    vix = market.get("^VIX")
    if vix:
        vix_chg = float(vix.get("change_pct", 0.0))
        if vix_chg > 3:
            score += 20
            reasons.append(f"VIX up {vix_chg:+.2f}%")
        if vix_chg > 6:
            score += 10
            reasons.append("VIX spike regime")

    # C) Market dump risk (0–25)
    qqq = market.get("QQQ")
    if qqq:
        qqq_chg = float(qqq.get("change_pct", 0.0))
        if qqq_chg < -1:
            score += 10
            reasons.append(f"QQQ down {qqq_chg:+.2f}%")
        if qqq_chg < -2:
            score += 15
            reasons.append("QQQ heavy selloff")

    # D) Headlines cluster (0–15)
    h = len(headlines)
    if h >= 1:
        score += 5
        reasons.append(f"Risk headlines matched: {h}")
    if h >= 3:
        score += 10
        reasons.append("Headline cluster (higher surprise risk)")

    # Clamp
    if score > 100:
        score = 100

    return score, reasons


def label_for_score(score: int) -> str:
    if score < 30:
        return "GREEN"
    if score < 60:
        return "YELLOW"
    return "RED"
