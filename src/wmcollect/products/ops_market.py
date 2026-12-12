"""Market analogues. Equity breadth is the stored-symbol universe, not the S&P 500."""

from __future__ import annotations

import json

from wmcollect.products.ai import AIError, parse_json_content
from wmcollect.products.context import Context
from wmcollect.products.formulas import (
    backtest_signals,
    breadth_snapshot,
    fear_greed_from_change,
    fear_greed_from_vix,
    robust_z,
    technical_signal,
)
from wmcollect.products.registry import handler
from wmcollect.products.result import ProductResult
from wmcollect.products.status import IMPLEMENTED, NEEDS_AI, NEEDS_DATA, PROXY

_BREADTH_METHOD = (
    "Percent of stored symbols whose latest close is above that symbol's own 20, 50, and 200 day average. "
    "The universe is the symbols in the warehouse price table. Official S&P 500 constituents are licensed and are not used. "
    "An empty universe returns unavailable rather than a substitute index."
)
_FEAR_METHOD = (
    "Local sentiment composite. Volatility uses VIX when stored: score = clip(100 - (vix - 12) / 28 * 100, 0, 100), so high VIX is fear. "
    "Cross-asset uses the stored BTC market-cap percent change: score = clip(50 + change * 5, 0, 100). "
    "AAII survey, put/call, and S&P breadth are not in the snapshots and stay degraded. "
    "CNN Fear & Greed is not copied. A composite is emitted only when at least two categories have a score; "
    "weights of those categories are renormalized."
)
_TECH_METHOD = (
    "Technicals from stored daily closes: SMA 5/10/20/60, Wilder RSI with period 12, and MACD 12/26/9. "
    "BUY when MA5 > MA20 and RSI12 < 70. SELL when MA5 < MA20 and RSI12 > 30. Otherwise HOLD. "
    "This is not investment advice. AI narrative is added only when the AI client is configured."
)


def _category(score: float | None, weight: float, inputs: dict) -> dict:
    degraded = score is None
    return {
        "score": score,
        "weight": weight,
        "contribution": None if score is None else round(score * weight, 2),
        "degraded": degraded,
        "inputsJson": json.dumps(inputs),
    }


@handler("GetFearGreedIndex")
def fear_greed(ctx: Context, request: dict) -> ProductResult:
    vix = _latest(ctx, "VIXCLS")
    change = _latest(ctx, "crypto:btc:market_cap_change_24h")
    volatility = None if vix is None else round(fear_greed_from_vix(vix[1]), 2)
    cross = None if change is None else round(fear_greed_from_change(change[1]), 2)
    categories = {
        "volatility": _category(volatility, 0.25, {"VIXCLS": None if vix is None else vix[1]}),
        "crossAsset": _category(cross, 0.15, {"btcMarketCapChange24h": None if change is None else change[1]}),
        "sentiment": _category(None, 0.15, {"aaii": "not stored"}),
        "breadth": _category(None, 0.15, {"sp500": "not used; constituents are licensed"}),
        "credit": _category(None, 0.10, {"hyOas": "not stored"}),
        "liquidity": _category(None, 0.05, {}),
        "macro": _category(None, 0.05, {}),
        "momentum": _category(None, 0.05, {}),
        "positioning": _category(None, 0.05, {}),
    }
    scored = [(name, item["score"], item["weight"]) for name, item in categories.items() if item["score"] is not None]
    composite = None
    label = ""
    if len(scored) >= 2:
        weight_sum = sum(weight for _, _, weight in scored)
        composite = round(sum(score * weight for _, score, weight in scored) / weight_sum, 2)
        label = _fg_label(composite)
    body = {
        "compositeScore": composite,
        "compositeLabel": label,
        "unavailable": composite is None,
        "seededAt": ctx.now,
        "vix": None if vix is None else vix[1],
        "aaiiBull": None,
        "aaiiBear": None,
        "cnnFearGreed": None,
        "cnnLabel": None,
        "pctAbove200d": None,
        "putCallRatio": None,
        "hySpread": None,
        "fsiValue": None,
        "fsiLabel": None,
        "fsiAsOf": None,
        "previousScore": None,
        "yield10y": None,
        "hygPrice": None,
        "tltPrice": None,
        "fedRate": None,
        "sectorPerformance": [],
        **categories,
    }
    headline = "composite withheld; fewer than two scored categories" if composite is None else f"composite {composite} ({label})"
    return ProductResult("GetFearGreedIndex", PROXY, _FEAR_METHOD, body, "Survey and S&P breadth components are omitted.", headline)


@handler("GetMarketBreadthHistory")
def breadth(ctx: Context, request: dict) -> ProductResult:
    symbols = ctx.store.price_symbols()
    closes = {symbol: [value for _, value in ctx.store.prices(symbol)] for symbol in symbols}
    current = breadth_snapshot(closes)
    unavailable = current["symbols"] == 0 or current["pctAbove20d"] is None
    history = []
    if not unavailable:
        history.append(
            {
                "date": ctx.day,
                "pctAbove20d": current["pctAbove20d"],
                "pctAbove50d": current["pctAbove50d"],
                "pctAbove200d": current["pctAbove200d"],
            }
        )
    return ProductResult(
        "GetMarketBreadthHistory",
        PROXY,
        _BREADTH_METHOD,
        {
            "currentPctAbove20d": current["pctAbove20d"],
            "currentPctAbove50d": current["pctAbove50d"],
            "currentPctAbove200d": current["pctAbove200d"],
            "history": history,
            "unavailable": unavailable,
            "updatedAt": ctx.now,
            "universe": "stored symbols, not the S&P 500",
            "symbolCount": current["symbols"],
        },
        "Not S&P 500 breadth.",
        "empty universe" if unavailable else f"{current['symbols']} symbols",
    )


@handler("GetPhysicalDivergenceIndex")
def physical(ctx: Context, request: dict) -> ProductResult:
    metals = request.get("metals") or ["gold"]
    if isinstance(metals, str):
        metals = [metals]
    readings = []
    indexes = []
    for metal in metals:
        points = ctx.store.premiums(str(metal))
        history = [value for _, value in points]
        current = history[-1] if history else None
        zed = None if current is None else robust_z(history[:-1] or history, current)
        index = None if zed is None else round(max(0.0, min(100.0, 50 + zed * 15)), 2)
        if index is not None:
            indexes.append(index)
        readings.append(
            {
                "metal": metal,
                "premium": current,
                "historyPoints": len(history),
                "robustZ": zed,
                "index": index,
                "methodologyVersion": "local-physical-1",
                "reason": "need at least 5 prior premium observations" if zed is None else "robust z of the latest premium against earlier observations",
                "provenance": "warehouse premiums table",
            }
        )
    composite_index = None if not indexes else round(sum(indexes) / len(indexes), 2)
    return ProductResult(
        "GetPhysicalDivergenceIndex",
        IMPLEMENTED,
        "Robust z-score of a metal's stored physical premium against its own earlier observations, using median and MAD. "
        "Index = clip(50 + 15 * z, 0, 100). Fewer than five prior points is not scored. "
        "The Shanghai Gold Exchange page stored by the collector is HTML and is not parsed into a premium.",
        {
            "composite": {
                "index": composite_index,
                "methodologyVersion": "local-physical-1",
                "state": "scored" if composite_index is not None else "insufficient_observations",
                "reason": "" if composite_index is not None else "no metal had five prior premium observations",
                "weights": {str(metal): 1 / len(metals) for metal in metals},
            },
            "evaluatedAt": ctx.now,
            "methodologyVersion": "local-physical-1",
            "readings": readings,
        },
        "",
        _physical_headline(composite_index, readings),
    )


def _physical_headline(composite_index, readings: list) -> str:
    if composite_index is not None:
        return f"index {composite_index}"
    points = sum(item["historyPoints"] for item in readings)
    if points == 0:
        return "not scored; 0 stored premiums; the SGE page is HTML"
    return f"not scored; {points} stored premiums, need 5 prior"


@handler("AnalyzeStock")
def analyze_stock(ctx: Context, request: dict) -> ProductResult:
    symbol = str(request.get("symbol") or "").upper()
    closes = [value for _, value in ctx.store.prices(symbol)] if symbol else []
    if len(closes) < 21:
        return ProductResult(
            "AnalyzeStock",
            NEEDS_DATA,
            _TECH_METHOD,
            {"symbol": symbol, "available": False, "summary": None, "provider": None, "model": None},
            "Needs at least 21 stored daily closes for the symbol. No price was invented.",
            "needs stored daily closes",
        )
    technicals = technical_signal(closes)
    provider = ""
    model = ""
    narrative = None
    gap = ctx.ai.chat_gap()
    if not gap:
        try:
            completed = ctx.ai.complete_json(
                task="stock",
                system="Return JSON with summary, whyNow, bullishFactors, riskFactors. This is not investment advice. Do not invent prices.",
                user=json.dumps({"symbol": symbol, "technicals": technicals}),
            )
            parsed = parse_json_content(completed.text)
            narrative = parsed
            provider = completed.provider
            model = completed.model
        except (AIError, json.JSONDecodeError, ValueError) as exc:
            gap = str(exc)
    body = {
        "symbol": symbol,
        "name": request.get("name") or symbol,
        "available": True,
        "engineVersion": "local-technical-1",
        "generatedAt": ctx.now,
        "analysisAt": ctx.now,
        **technicals,
        "signalScore": _signal_score(technicals["signal"]),
        "summary": None if not narrative else narrative.get("summary"),
        "whyNow": None if not narrative else narrative.get("whyNow"),
        "bullishFactors": [] if not narrative else narrative.get("bullishFactors") or [],
        "riskFactors": [] if not narrative else narrative.get("riskFactors") or [],
        "provider": provider or None,
        "model": model or None,
        "fallback": False,
        "display": "Not investment advice. Local technical analogue.",
    }
    if narrative:
        analysis_id = ctx.store.next_id("an")
        body["analysisId"] = analysis_id
        ctx.store.save_stock_analysis(
            {
                "id": analysis_id,
                "symbol": symbol,
                "provider": provider,
                "model": model,
                "payload_json": json.dumps(body),
                "created_at": ctx.now,
            }
        )
        ctx.store.commit()
    status = IMPLEMENTED if narrative else NEEDS_AI
    headline = f"{symbol} {technicals['signal']}" + ("" if narrative else "; narrative needs AI config")
    limitation = "" if narrative else gap
    return ProductResult("AnalyzeStock", status, _TECH_METHOD, body, limitation, headline, provider, model)


@handler("BacktestStock")
def backtest_stock(ctx: Context, request: dict) -> ProductResult:
    symbol = str(request.get("symbol") or "").upper()
    window = int(request.get("eval_window_days") or request.get("evalWindowDays") or 5)
    closes = [value for _, value in ctx.store.prices(symbol)] if symbol else []
    method = _TECH_METHOD + f" Each BUY or SELL is held for {window} sessions. The signed return is the long return for BUY and its negative for SELL."
    replay = backtest_signals(closes, window)
    if not replay.get("available"):
        return ProductResult(
            "BacktestStock",
            NEEDS_DATA,
            method,
            {"symbol": symbol, "available": False, "evaluations": [], "evalWindowDays": window},
            "Needs stored daily closes covering the moving averages plus the hold window.",
            "needs stored daily closes",
        )
    evaluations = replay["evaluations"][-50:]
    body = {
        "symbol": symbol,
        "name": request.get("name") or symbol,
        "available": True,
        "engineVersion": "local-technical-1",
        "evalWindowDays": window,
        "evaluationsRun": len(replay["evaluations"]),
        "actionableEvaluations": len(replay["evaluations"]),
        "evaluations": evaluations,
        "winRate": replay.get("winRate"),
        "avgSimulatedReturnPct": replay.get("avgSimulatedReturnPct"),
        "cumulativeSimulatedReturnPct": replay.get("cumulativeSimulatedReturnPct"),
        "latestSignal": replay.get("latestSignal"),
        "directionAccuracy": replay.get("winRate"),
        "generatedAt": ctx.now,
        "ratingBasis": "technical signal only",
        "summary": "Local technical replay. Not investment advice.",
        "display": "Not a WorldMonitor backtest.",
    }
    backtest_id = ctx.store.next_id("bt")
    ctx.store.save_backtest(
        {"id": backtest_id, "symbol": symbol, "window_days": window, "payload_json": json.dumps(body), "created_at": ctx.now}
    )
    ctx.store.commit()
    return ProductResult("BacktestStock", IMPLEMENTED, method, body, "", f"{symbol} win rate {replay.get('winRate')}")


@handler("GetStockAnalysisHistory")
def analysis_history(ctx: Context, request: dict) -> ProductResult:
    symbols = request.get("symbols") or []
    if isinstance(symbols, str):
        symbols = [symbols]
    rows = ctx.store.stock_analyses(str(symbols[0]).upper()) if len(symbols) == 1 else ctx.store.stock_analyses()
    grouped: dict[str, list] = {}
    for row in rows:
        if symbols and row["symbol"] not in {item.upper() for item in symbols}:
            continue
        grouped.setdefault(row["symbol"], []).append(
            {"analysisId": row["id"], "provider": row["provider"], "model": row["model"], "createdAt": row["created_at"], "snapshot": json.loads(row["payload_json"])}
        )
    items = [{"symbol": symbol, "snapshots": snapshots} for symbol, snapshots in grouped.items()]
    return ProductResult(
        "GetStockAnalysisHistory",
        IMPLEMENTED,
        "Reads stock analyses previously stored by AnalyzeStock, including the provider and model that wrote each narrative.",
        {"items": items},
        "",
        f"{sum(len(item['snapshots']) for item in items)} stored analyses",
    )


@handler("ListStoredStockBacktests")
def stored_backtests(ctx: Context, request: dict) -> ProductResult:
    symbols = request.get("symbols") or []
    if isinstance(symbols, str):
        symbols = [symbols]
    window = request.get("eval_window_days")
    rows = ctx.store.backtests(str(symbols[0]).upper() if len(symbols) == 1 else "", int(window) if window else None)
    items = []
    for row in rows:
        if symbols and row["symbol"] not in {item.upper() for item in symbols}:
            continue
        payload = json.loads(row["payload_json"])
        payload["backtestId"] = row["id"]
        items.append(payload)
    return ProductResult(
        "ListStoredStockBacktests",
        IMPLEMENTED,
        "Reads technical backtests previously stored by BacktestStock.",
        {"items": items},
        "",
        f"{len(items)} stored backtests",
    )


def _latest(ctx: Context, series_id: str) -> tuple[str, float] | None:
    points = [(day, value) for day, value in ctx.store.observations(series_id) if day <= ctx.day]
    return points[-1] if points else None


def _fg_label(score: float) -> str:
    if score < 25:
        return "extreme fear"
    if score < 45:
        return "fear"
    if score < 55:
        return "neutral"
    if score < 75:
        return "greed"
    return "extreme greed"


def _signal_score(signal: str) -> int:
    return {"BUY": 1, "HOLD": 0, "SELL": -1}.get(signal, 0)
