"""Pure formulas for local analogues. No network and no model calls."""

from __future__ import annotations

import math
from collections.abc import Sequence

from wmcollect.products.reference import (
    STRESS_WEIGHT,
    STRUCTURAL_WEIGHT,
    STRESS_SERIES,
    chokepoint_by_id,
)


def clip(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def mean(values: Sequence[float]) -> float | None:
    if not values:
        return None
    return sum(values) / len(values)


def stress_score(series_id: str, value: float) -> float:
    if series_id == "STLFSI4":
        return clip(50 + 25 * value, 0, 100)
    if series_id == "VIXCLS":
        return clip((value - 12) / 28 * 100, 0, 100)
    if series_id == "BAMLH0A0HYM2":
        return clip(value / 8 * 100, 0, 100)
    if series_id == "BAMLC0A0CM":
        return clip(value / 3 * 100, 0, 100)
    if series_id == "T10Y2Y":
        return clip((1.5 - value) / 3 * 100, 0, 100)
    if series_id == "UNRATE":
        return clip((value - 3.5) / 6.5 * 100, 0, 100)
    raise KeyError(series_id)


def stress_label(score: float) -> str:
    if score <= 25:
        return "calm"
    if score <= 50:
        return "moderate"
    if score <= 75:
        return "elevated"
    return "severe"


def composite_stress(present: list[tuple[str, float]]) -> tuple[float | None, str]:
    """Equal-weight mean of the component scores that are present."""
    if not present:
        return None, ""
    weight = 1 / len(STRESS_SERIES)
    total_weight = weight * len(present)
    score = sum(stress_score(series_id, value) * weight for series_id, value in present) / total_weight
    rounded = round(score, 2)
    return rounded, stress_label(rounded)


def macro_verdict(series_id: str, latest: float | None, previous: float | None = None) -> str:
    if series_id == "CPIAUCSL":
        if latest is None or previous is None or previous == 0:
            return "UNKNOWN"
        yoy = (latest / previous - 1) * 100
        if 1 <= yoy <= 3:
            return "BUY"
        if yoy > 4 or yoy < 0:
            return "CASH"
        return "UNKNOWN"
    if latest is None:
        return "UNKNOWN"
    if series_id == "T10Y2Y":
        if latest > 0.25:
            return "BUY"
        if latest < 0:
            return "CASH"
        return "UNKNOWN"
    if series_id == "UNRATE":
        if latest < 4.2:
            return "BUY"
        if latest > 5.5:
            return "CASH"
        return "UNKNOWN"
    if series_id == "VIXCLS":
        if latest < 18:
            return "BUY"
        if latest > 28:
            return "CASH"
        return "UNKNOWN"
    if series_id == "BAMLH0A0HYM2":
        if latest < 4:
            return "BUY"
        if latest > 6:
            return "CASH"
        return "UNKNOWN"
    if series_id == "STLFSI4":
        if latest < 0:
            return "BUY"
        if latest > 1:
            return "CASH"
        return "UNKNOWN"
    if series_id == "ICSA":
        if latest < 250000:
            return "BUY"
        if latest > 350000:
            return "CASH"
        return "UNKNOWN"
    return "UNKNOWN"


def overall_macro_verdict(signals: Sequence[str]) -> str:
    buy = sum(1 for item in signals if item == "BUY")
    cash = sum(1 for item in signals if item == "CASH")
    if buy >= 4 and cash == 0:
        return "BUY"
    if cash >= 4 and buy == 0:
        return "CASH"
    return "UNKNOWN"


def fear_greed_from_vix(vix: float) -> float:
    """High VIX is fear. 12 maps to 100 (greed) and 40 maps to 0 (fear)."""
    return clip(100 - (vix - 12) / 28 * 100, 0, 100)


def fear_greed_from_change(percent: float) -> float:
    """A -10 percent move maps to 0 and +10 percent maps to 100."""
    return clip(50 + percent * 5, 0, 100)


def debt_to_gdp_resilience(debt: float, gdp: float) -> float | None:
    if gdp <= 0:
        return None
    ratio = debt / gdp
    return round(clip(100 - max(0.0, ratio - 0.6) / 1.2 * 100, 0, 100), 2)


def score_to_band(score: float) -> int:
    """Map a 0-100 score onto a 1-5 band. 5 is the stronger end."""
    if score >= 80:
        return 5
    if score >= 60:
        return 4
    if score >= 40:
        return 3
    if score >= 20:
        return 2
    return 1


def robust_z(history: Sequence[float], current: float) -> float | None:
    if len(history) < 5:
        return None
    ordered = sorted(history)
    mid = ordered[len(ordered) // 2]
    deviations = sorted(abs(item - mid) for item in ordered)
    mad = deviations[len(deviations) // 2]
    if mad == 0:
        return 0.0
    return round((current - mid) / (1.4826 * mad), 3)


def moving_average(values: Sequence[float], window: int) -> float | None:
    if len(values) < window or window <= 0:
        return None
    return sum(values[-window:]) / window


def rsi(values: Sequence[float], period: int = 12) -> float | None:
    if len(values) <= period:
        return None
    gains: list[float] = []
    losses: list[float] = []
    for previous, current in zip(values, values[1:]):
        delta = current - previous
        gains.append(max(delta, 0.0))
        losses.append(max(-delta, 0.0))
    average_gain = sum(gains[:period]) / period
    average_loss = sum(losses[:period]) / period
    for gain, loss in zip(gains[period:], losses[period:]):
        average_gain = (average_gain * (period - 1) + gain) / period
        average_loss = (average_loss * (period - 1) + loss) / period
    if average_loss == 0:
        return 100.0
    relative = average_gain / average_loss
    return round(100 - (100 / (1 + relative)), 2)


def _ema(values: Sequence[float], period: int) -> list[float]:
    if not values:
        return []
    alpha = 2 / (period + 1)
    out = [values[0]]
    for value in values[1:]:
        out.append(value * alpha + out[-1] * (1 - alpha))
    return out


def macd(values: Sequence[float]) -> tuple[float | None, float | None, float | None]:
    if len(values) < 26:
        return None, None, None
    ema12 = _ema(values, 12)
    ema26 = _ema(values, 26)
    line = [left - right for left, right in zip(ema12, ema26)]
    signal = _ema(line, 9)
    dif = round(line[-1], 4)
    dea = round(signal[-1], 4)
    return dif, dea, round(dif - dea, 4)


def technical_signal(closes: Sequence[float]) -> dict:
    last = closes[-1] if closes else None
    ma5 = moving_average(closes, 5)
    ma10 = moving_average(closes, 10)
    ma20 = moving_average(closes, 20)
    ma60 = moving_average(closes, 60)
    rsi12 = rsi(closes, 12)
    dif, dea, hist = macd(closes)
    signal = "HOLD"
    if ma5 is not None and ma20 is not None and rsi12 is not None:
        if ma5 > ma20 and rsi12 < 70:
            signal = "BUY"
        elif ma5 < ma20 and rsi12 > 30:
            signal = "SELL"
    return {
        "currentPrice": None if last is None else round(last, 4),
        "ma5": None if ma5 is None else round(ma5, 4),
        "ma10": None if ma10 is None else round(ma10, 4),
        "ma20": None if ma20 is None else round(ma20, 4),
        "ma60": None if ma60 is None else round(ma60, 4),
        "rsi12": rsi12,
        "macdDif": dif,
        "macdDea": dea,
        "macdBar": hist,
        "signal": signal,
    }


def breadth_snapshot(closes_by_symbol: dict[str, list[float]]) -> dict:
    """Share of symbols whose latest close is above their own moving average.

    The universe is whatever symbols were stored. It is not the S&P 500.
    """
    above = {20: 0, 50: 0, 200: 0}
    eligible = {20: 0, 50: 0, 200: 0}
    for closes in closes_by_symbol.values():
        if not closes:
            continue
        last = closes[-1]
        for window in (20, 50, 200):
            average = moving_average(closes, window)
            if average is None:
                continue
            eligible[window] += 1
            if last > average:
                above[window] += 1

    def pct(window: int) -> float | None:
        if eligible[window] == 0:
            return None
        return round(100 * above[window] / eligible[window], 2)

    return {
        "symbols": len(closes_by_symbol),
        "pctAbove20d": pct(20),
        "pctAbove50d": pct(50),
        "pctAbove200d": pct(200),
    }


def live_stress(points: Sequence[tuple[str, float]]) -> tuple[float, float | None]:
    """Return (stress 0-1, live flow ratio). One point means no stress evidence."""
    if len(points) < 2:
        return 0.0, (1.0 if points else None)
    ordered = sorted(points, key=lambda item: item[0])
    baseline_values = [value for _, value in ordered[:-1]]
    baseline = sum(baseline_values) / len(baseline_values)
    current = ordered[-1][1]
    if baseline <= 0:
        return 0.0, None
    ratio = current / baseline
    stress = clip((baseline - current) / baseline, 0, 1)
    return stress, round(ratio, 4)


def exposure_components(shares: dict[str, float], tanker_points: dict[str, list[tuple[str, float]]]) -> dict:
    components = []
    for chokepoint_id, share in sorted(shares.items()):
        meta = chokepoint_by_id(chokepoint_id) or {"id": chokepoint_id, "label": chokepoint_id, "oil_kbd": 0}
        stress, ratio = live_stress(tanker_points.get(chokepoint_id, []))
        score = round(100 * share * (STRUCTURAL_WEIGHT + STRESS_WEIGHT * stress), 2)
        components.append(
            {
                "chokepointId": meta["id"],
                "label": meta.get("label", chokepoint_id),
                "exposureShare": share,
                "liveStress": round(stress, 4),
                "liveFlowRatio": ratio,
                "score": score,
                "oilKbdConstant": meta.get("oil_kbd", 0),
            }
        )
    total = round(min(100.0, sum(item["score"] for item in components)), 2)
    primary = ""
    if components:
        primary = max(components, key=lambda item: item["score"])["chokepointId"]
    return {"exposures": components, "vulnerabilityIndex": total, "primaryChokepointId": primary}


def crude_loss_kbd(chokepoint_id: str, country_share: float, disruption_pct: float) -> float | None:
    meta = chokepoint_by_id(chokepoint_id)
    if not meta or not meta.get("oil_kbd"):
        return None
    return round(meta["oil_kbd"] * (disruption_pct / 100) * country_share, 2)


def war_risk_tier(index: float | None) -> str:
    if index is None:
        return "unknown"
    if index < 25:
        return "low"
    if index < 50:
        return "medium"
    if index < 75:
        return "high"
    return "severe"


def zscore(current: float, history: Sequence[float]) -> tuple[float | None, float | None, bool]:
    if len(history) < 2:
        return None, (mean(history) if history else None), True
    baseline = sum(history) / len(history)
    variance = sum((item - baseline) ** 2 for item in history) / len(history)
    std = math.sqrt(variance)
    if std == 0:
        return 0.0, baseline, len(history) < 8
    return round((current - baseline) / std, 3), round(baseline, 3), len(history) < 8


def cosine(left: Sequence[float], right: Sequence[float]) -> float:
    if not left or not right or len(left) != len(right):
        return 0.0
    dot = sum(a * b for a, b in zip(left, right))
    left_norm = math.sqrt(sum(a * a for a in left))
    right_norm = math.sqrt(sum(b * b for b in right))
    if left_norm == 0 or right_norm == 0:
        return 0.0
    return dot / (left_norm * right_norm)


def backtest_signals(closes: Sequence[float], window: int) -> dict:
    """Replay the technical signal. Each actionable day is held for ``window`` sessions."""
    if len(closes) < window + 21:
        return {"available": False, "evaluations": []}
    evaluations = []
    for index in range(20, len(closes) - window):
        snapshot = technical_signal(closes[: index + 1])
        signal = snapshot["signal"]
        if signal not in {"BUY", "SELL"}:
            continue
        entry = closes[index]
        exit_price = closes[index + window]
        if entry == 0:
            continue
        raw = (exit_price / entry - 1) * 100
        signed = raw if signal == "BUY" else -raw
        evaluations.append(
            {
                "signal": signal,
                "entryPrice": round(entry, 4),
                "exitPrice": round(exit_price, 4),
                "simulatedReturnPct": round(signed, 3),
                "outcome": "win" if signed > 0 else "loss",
                "directionCorrect": signed > 0,
            }
        )
    if not evaluations:
        return {"available": True, "evaluations": [], "winRate": None, "avgSimulatedReturnPct": None}
    wins = sum(1 for item in evaluations if item["directionCorrect"])
    average = sum(item["simulatedReturnPct"] for item in evaluations) / len(evaluations)
    cumulative = 1.0
    for item in evaluations:
        cumulative *= 1 + item["simulatedReturnPct"] / 100
    return {
        "available": True,
        "evaluations": evaluations,
        "winRate": round(wins / len(evaluations), 3),
        "avgSimulatedReturnPct": round(average, 3),
        "cumulativeSimulatedReturnPct": round((cumulative - 1) * 100, 3),
        "latestSignal": evaluations[-1]["signal"],
    }
