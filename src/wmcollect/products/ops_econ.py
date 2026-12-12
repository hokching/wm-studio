"""Local economic analogues. FRED series are read from the warehouse, not invented."""

from __future__ import annotations

import json

from wmcollect.products.context import Context
from wmcollect.products.formulas import composite_stress, macro_verdict, overall_macro_verdict, stress_label, stress_score
from wmcollect.products.reference import MACRO_RULES, STRESS_SERIES
from wmcollect.products.registry import handler
from wmcollect.products.result import ProductResult
from wmcollect.products.status import IMPLEMENTED, NEEDS_DATA

_STRESS_METHOD = (
    "Local equal-weight 0-100 stress index from six FRED series: STLFSI4, VIXCLS, BAMLH0A0HYM2, "
    "BAMLC0A0CM, T10Y2Y, and UNRATE. Each series is mapped with the rule stored on the component. "
    "The composite is the mean of the components that are present. Missing series stay missing and "
    "are not filled with zero. This is not the WorldMonitor Economic Stress Index and not STLFSI4 itself. "
    "Observations come from the warehouse. A products run copies them from FRED only when FRED_API_KEY is set."
)
_MACRO_METHOD = (
    "Seven local rules, one per series, returning BUY, CASH, or UNKNOWN. "
    "The overall verdict is BUY only when at least four signals are BUY and none are CASH, "
    "and CASH only when at least four are CASH and none are BUY. Otherwise UNKNOWN. "
    "A missing series is UNKNOWN. These thresholds are documented in the module and are not WorldMonitor's."
)
_NOWCAST_METHOD = (
    "No-lookahead comparison of warehouse series china:official and china:proxy:* dated on or before generatedAt. "
    "The gap is official minus the mean of the proxy indexes, and only when both exist in index points. "
    "A headline count is stored as a proxy family but is not subtracted from an official index. "
    "No number is emitted when the official series is absent."
)


def _latest(ctx: Context, series_id: str) -> tuple[str, float] | None:
    points = [(day, value) for day, value in ctx.store.observations(series_id) if day <= ctx.day]
    if not points:
        return None
    return points[-1]


@handler("GetEconomicStress")
def economic_stress(ctx: Context, request: dict) -> ProductResult:
    components = []
    present = []
    for spec in STRESS_SERIES:
        point = _latest(ctx, spec["id"])
        missing = point is None
        raw = None if missing else point[1]
        score = None if missing else round(stress_score(spec["id"], raw), 2)
        if not missing:
            present.append((spec["id"], raw))
        components.append(
            {
                "id": spec["id"],
                "label": spec["label"],
                "rawValue": raw,
                "score": score,
                "weight": round(spec["weight"], 4),
                "missing": missing,
                "map": spec["note"],
            }
        )
    composite, label = composite_stress(present)
    if composite is None:
        return ProductResult(
            "GetEconomicStress",
            NEEDS_DATA,
            _STRESS_METHOD,
            {"components": components, "compositeScore": None, "label": "", "seededAt": ctx.now, "unavailable": True},
            "FRED_API_KEY is not set and no observations for the six series are in the warehouse.",
            "unavailable; needs FRED observations",
        )
    return ProductResult(
        "GetEconomicStress",
        IMPLEMENTED,
        _STRESS_METHOD,
        {
            "components": components,
            "compositeScore": composite,
            "label": label or stress_label(composite),
            "seededAt": ctx.now,
            "unavailable": False,
        },
        "Composite uses only components that had a value.",
        f"composite {composite} ({label})",
    )


@handler("GetMacroSignals")
def macro_signals(ctx: Context, request: dict) -> ProductResult:
    signals = []
    any_value = False
    for signal_id, series_id, label, rule in MACRO_RULES:
        points = [(day, value) for day, value in ctx.store.observations(series_id) if day <= ctx.day]
        latest = points[-1][1] if points else None
        previous = None
        if series_id == "CPIAUCSL" and len(points) >= 2:
            previous = _year_ago(points)
        verdict = macro_verdict(series_id, latest, previous)
        if latest is not None:
            any_value = True
        signals.append(
            {
                "id": signal_id,
                "seriesId": series_id,
                "label": label,
                "rule": rule,
                "rawValue": latest,
                "verdict": verdict,
                "missing": latest is None and not (series_id == "CPIAUCSL" and previous is not None),
            }
        )
    verdicts = [item["verdict"] for item in signals]
    overall = overall_macro_verdict(verdicts) if any_value else "UNKNOWN"
    bullish = sum(1 for item in verdicts if item == "BUY")
    body = {
        "bullishCount": bullish,
        "meta": {"method": "local-macro-1", "rules": "equal voice; no proprietary weights"},
        "signals": signals,
        "timestamp": ctx.now,
        "totalCount": len(signals),
        "unavailable": not any_value,
        "verdict": overall,
    }
    if not any_value:
        return ProductResult(
            "GetMacroSignals",
            NEEDS_DATA,
            _MACRO_METHOD,
            body,
            "Needs FRED observations for T10Y2Y, UNRATE, VIXCLS, BAMLH0A0HYM2, STLFSI4, CPIAUCSL, and ICSA.",
            "UNKNOWN; needs FRED observations",
        )
    return ProductResult("GetMacroSignals", IMPLEMENTED, _MACRO_METHOD, body, "", f"verdict {overall}")


@handler("GetChinaActivityNowcast")
def china_nowcast(ctx: Context, request: dict) -> ProductResult:
    official = [(day, value) for day, value in ctx.store.observations("china:official") if day <= ctx.day]
    proxies = []
    # Headline count is recorded, but it is not an index and is not differenced against the official pulse.
    headlines = [(day, value) for day, value in ctx.store.observations("proxy:china:headlines") if day <= ctx.day]
    proxy_rows = ctx.store.conn.execute(
        "SELECT DISTINCT series_id FROM observations WHERE series_id LIKE 'china:proxy:%'"
    ).fetchall()
    for row in proxy_rows:
        points = [(day, value) for day, value in ctx.store.observations(row["series_id"]) if day <= ctx.day]
        if points:
            proxies.append({"seriesId": row["series_id"], "date": points[-1][0], "value": points[-1][1]})
    payload = {
        "official": None if not official else {"date": official[-1][0], "value": official[-1][1]},
        "proxyIndexes": proxies,
        "headlineCount": None if not headlines else {"date": headlines[-1][0], "value": headlines[-1][1]},
        "gap": None,
        "excludedFuturePoints": True,
    }
    state = "official_missing"
    if official and proxies:
        gap = official[-1][1] - (sum(item["value"] for item in proxies) / len(proxies))
        payload["gap"] = round(gap, 4)
        state = "compared"
    elif official:
        state = "proxy_missing"
    return ProductResult(
        "GetChinaActivityNowcast",
        IMPLEMENTED,
        _NOWCAST_METHOD,
        {
            "comparisonState": state,
            "generatedAt": ctx.now,
            "methodVersion": "local-china-nowcast-1",
            "payloadJson": json.dumps(payload),
            "upstreamUnavailable": state != "compared",
        },
        "No nowcast number is produced unless both an official index and at least one proxy index are stored.",
        _nowcast_headline(state, payload),
    )


def _nowcast_headline(state: str, payload: dict) -> str:
    count = payload.get("headlineCount")
    if state == "official_missing" and isinstance(count, dict):
        return f"official_missing; stored headline count {count['value']:g} is not an index"
    return state


def _year_ago(points: list[tuple[str, float]]) -> float | None:
    latest_day = points[-1][0]
    target = _shift_year(latest_day)
    earlier = [value for day, value in points if day <= target]
    if not earlier:
        return None
    return earlier[-1]


def _shift_year(day: str) -> str:
    year = int(day[:4]) - 1
    return f"{year}{day[4:]}"
