"""Intelligence analogues. Model text is returned only from the configured AI client."""

from __future__ import annotations

import hashlib
import json

from wmcollect.products.ai import AIError, parse_json_content
from wmcollect.products.context import Context
from wmcollect.products.formulas import cosine
from wmcollect.products.reference import EVENT_CATEGORIES, REGIONS, SEVERITIES, country_name
from wmcollect.products.registry import handler
from wmcollect.products.result import ProductResult
from wmcollect.products.status import IMPLEMENTED, NEEDS_AI

_CLASSIFY_SYSTEM = (
    "You classify one headline. Return a JSON object with keys category, subcategory, severity, confidence, analysis, entities. "
    f"category must be one of: {', '.join(EVENT_CATEGORIES)}. "
    f"severity must be one of: {', '.join(SEVERITIES)}. "
    "confidence is a number from 0 to 1. entities is an array of strings. "
    "Do not claim the result is a WorldMonitor classification."
)


def _events(ctx: Context, limit: int = 200) -> list:
    return ctx.store.list_events(limit=limit)


def _record(row, score: float | None = None) -> dict:
    return {
        "id": str(row["id"]),
        "domain": row["domain"],
        "country": row["country"],
        "category": row["category"],
        "title": row["title"],
        "summary": row["summary"],
        "sourceUrl": row["url"],
        "occurredAt": row["occurred_at"],
        "ingestedAt": row["occurred_at"],
        "resource": row["source"],
        "score": score,
    }


def _complete(ctx: Context, task: str, system: str, user: str) -> tuple[dict | None, str, str, str]:
    gap = ctx.ai.chat_gap()
    if gap:
        return None, "", "", gap
    try:
        completed = ctx.ai.complete_json(task=task, system=system, user=user)
        return parse_json_content(completed.text), completed.provider, completed.model, ""
    except (AIError, json.JSONDecodeError, ValueError) as exc:
        return None, ctx.ai.settings.provider, ctx.ai.settings.model, str(exc)


@handler("ClassifyEvent")
def classify_event(ctx: Context, request: dict) -> ProductResult:
    title = str(request.get("title") or "").strip()
    method = (
        "Sends the headline to the configured chat model and asks for one of 14 local categories "
        f"({', '.join(EVENT_CATEGORIES)}) and the OpenAPI severity enum. "
        "Results are cached for 24 hours under the provider and model that produced them. "
        "If the AI client is not configured, no category is guessed."
    )
    if not title:
        return ProductResult("ClassifyEvent", NEEDS_AI, method, {"classification": None}, "title is required", "title required")
    cache_key = "classify:" + hashlib.sha256(json.dumps({"title": title, "model": ctx.ai.settings.model, "provider": ctx.ai.settings.provider}, sort_keys=True).encode()).hexdigest()
    cached = ctx.store.get_ai(cache_key)
    if cached and ctx.ai.chat_ready():
        return ProductResult(
            "ClassifyEvent",
            IMPLEMENTED,
            method,
            {"classification": cached["output"]},
            "Returned from the local 24-hour cache.",
            cached["output"].get("category", ""),
            cached["provider"],
            cached["model"],
        )
    payload, provider, model, gap = _complete(
        ctx,
        "classify",
        _CLASSIFY_SYSTEM,
        json.dumps({"title": title, "description": request.get("description") or "", "source": request.get("source") or "", "country": request.get("country") or ""}),
    )
    if payload is None:
        return ProductResult("ClassifyEvent", NEEDS_AI, method, {"classification": None}, gap, "needs AI config" if "not set" in gap or "empty" in gap else gap, provider, model)
    if payload.get("category") not in EVENT_CATEGORIES or payload.get("severity") not in SEVERITIES:
        return ProductResult("ClassifyEvent", NEEDS_AI, method, {"classification": None}, "Model output failed category or severity validation and was discarded.", "model output rejected", provider, model)
    try:
        confidence = float(payload.get("confidence"))
    except (TypeError, ValueError):
        confidence = -1
    if not 0 <= confidence <= 1:
        return ProductResult("ClassifyEvent", NEEDS_AI, method, {"classification": None}, "Model confidence was outside 0 to 1 and was discarded.", "model output rejected", provider, model)
    classification = {
        "category": payload["category"],
        "subcategory": str(payload.get("subcategory") or ""),
        "severity": payload["severity"],
        "confidence": confidence,
        "analysis": str(payload.get("analysis") or ""),
        "entities": [str(item) for item in payload.get("entities") or []],
    }
    ctx.store.save_ai(cache_key, "ClassifyEvent", provider, model, ctx.now, classification)
    ctx.store.commit()
    return ProductResult("ClassifyEvent", IMPLEMENTED, method, {"classification": classification}, "", classification["category"], provider, model)


@handler("DeductSituation")
def deduct(ctx: Context, request: dict) -> ProductResult:
    method = "Sends the query and geography to the configured chat model. No reasoning text is written when the AI client is not configured."
    query = str(request.get("query") or "").strip()
    payload, provider, model, gap = _complete(
        ctx,
        "situation",
        "Return JSON with an analysis string. Base it only on the user text. Say that this is a local analogue.",
        json.dumps({"query": query, "geoContext": request.get("geoContext") or "", "framework": request.get("framework") or ""}),
    )
    if payload is None or not str(payload.get("analysis") or "").strip():
        return ProductResult("DeductSituation", NEEDS_AI, method, {"analysis": None, "model": model or None, "provider": provider or None}, gap or "empty analysis", "needs AI config", provider, model)
    ctx.store.save_ai("deduct:" + hashlib.sha256(query.encode()).hexdigest(), "DeductSituation", provider, model, ctx.now, payload)
    ctx.store.commit()
    return ProductResult("DeductSituation", IMPLEMENTED, method, {"analysis": payload["analysis"], "model": model, "provider": provider}, "", "analysis stored", provider, model)


@handler("SummarizeArticle")
def summarize(ctx: Context, request: dict) -> ProductResult:
    method = "Summarizes the supplied headlines and bodies with the configured chat model. The cache key is a hash of the inputs. No summary is invented when AI is not configured."
    cache_key = _summary_key(request)
    payload, provider, model, gap = _complete(
        ctx,
        "summarize",
        "Return JSON with a summary string. Do not add facts that are not in the user text.",
        json.dumps(
            {
                "headlines": request.get("headlines") or [],
                "bodies": request.get("bodies") or [],
                "lang": request.get("lang") or "",
                "mode": request.get("mode") or "",
            }
        ),
    )
    if payload is None or not str(payload.get("summary") or "").strip():
        return ProductResult(
            "SummarizeArticle",
            NEEDS_AI,
            method,
            {"status": "needs_ai_config", "summary": None, "provider": None, "model": None, "fallback": False, "tokens": None, "error": gap, "errorType": "needs_ai_config", "statusDetail": gap},
            gap,
            "needs AI config",
        )
    output = {"summary": payload["summary"], "tokens": payload.get("tokens")}
    ctx.store.save_ai(cache_key, "SummarizeArticle", provider, model, ctx.now, output)
    ctx.store.commit()
    return ProductResult(
        "SummarizeArticle",
        IMPLEMENTED,
        method,
        {"status": "ok", "summary": output["summary"], "provider": provider, "model": model, "fallback": False, "tokens": output.get("tokens"), "error": None, "errorType": None, "statusDetail": ""},
        "",
        "summary stored",
        provider,
        model,
    )


@handler("GetSummarizeArticleCache")
def summary_cache(ctx: Context, request: dict) -> ProductResult:
    cache_key = str(request.get("cache_key") or request.get("cacheKey") or "")
    method = "Reads a summary previously stored by SummarizeArticle. It does not call a model."
    found = ctx.store.get_ai(cache_key) if cache_key else None
    if not found:
        return ProductResult(
            "GetSummarizeArticleCache",
            IMPLEMENTED,
            method,
            {"status": "not_found", "summary": None, "provider": None, "model": None, "fallback": False, "tokens": None, "error": None, "errorType": None, "statusDetail": "no stored summary for that cache key"},
            "",
            "not found",
        )
    return ProductResult(
        "GetSummarizeArticleCache",
        IMPLEMENTED,
        method,
        {
            "status": "ok",
            "summary": found["output"].get("summary"),
            "provider": found["provider"],
            "model": found["model"],
            "fallback": False,
            "tokens": found["output"].get("tokens"),
            "error": None,
            "errorType": None,
            "statusDetail": "",
        },
        "",
        f"cached {found['provider']}/{found['model']}",
        found["provider"],
        found["model"],
    )


@handler("ListMarketImplications")
def implications(ctx: Context, request: dict) -> ProductResult:
    method = "Asks the configured model for trade-implication cards from stored headlines. Cards are not filled in when AI is not configured. This is not investment advice."
    titles = [row["title"] for row in _events(ctx, 12)]
    payload, provider, model, gap = _complete(
        ctx,
        "implications",
        "Return JSON with a cards array. Each card has title, name, ticker, direction, timeframe, confidence, driver, narrative, transmissionChain, riskCaveat. "
        "If the evidence is thin, return an empty cards array. Not investment advice.",
        json.dumps({"headlines": titles, "frameworkId": request.get("frameworkId") or ""}),
    )
    if payload is None:
        return ProductResult(
            "ListMarketImplications",
            NEEDS_AI,
            method,
            {"cards": [], "degraded": False, "emptyReason": "needs_ai_config", "generatedAt": ctx.now},
            gap,
            "needs AI config",
        )
    cards = payload.get("cards") if isinstance(payload.get("cards"), list) else []
    return ProductResult(
        "ListMarketImplications",
        IMPLEMENTED,
        method,
        {"cards": cards, "degraded": False, "emptyReason": "" if cards else "model returned no cards", "generatedAt": ctx.now},
        "Not investment advice.",
        f"{len(cards)} cards",
        provider,
        model,
    )


@handler("GetCountryIntelBrief")
def country_brief(ctx: Context, request: dict) -> ProductResult:
    iso2 = str(request.get("country_code") or request.get("countryCode") or "").upper()
    evidence = _evidence(ctx, iso2)
    method = "Evidence lines are taken from stored events that name the country. The brief text itself comes only from the configured model."
    payload, provider, model, gap = _complete(
        ctx,
        "brief",
        "Return JSON with a brief string. Use only the evidence list. If it is empty, say the stored sample has no matching events.",
        json.dumps({"country": iso2, "evidence": evidence}),
    )
    if payload is None or not str(payload.get("brief") or "").strip():
        return ProductResult(
            "GetCountryIntelBrief",
            NEEDS_AI,
            method,
            {"brief": None, "countryCode": iso2, "countryName": country_name(iso2), "evidence": evidence, "generatedAt": ctx.now, "model": None, "sources": _sources(ctx, iso2)},
            gap or "empty brief",
            "needs AI config",
            inputs=["stored events"],
        )
    return ProductResult(
        "GetCountryIntelBrief",
        IMPLEMENTED,
        method,
        {
            "brief": payload["brief"],
            "countryCode": iso2,
            "countryName": country_name(iso2),
            "evidence": evidence,
            "generatedAt": ctx.now,
            "model": model,
            "sources": _sources(ctx, iso2),
        },
        "",
        f"brief for {iso2}",
        provider,
        model,
        inputs=["stored events"],
    )


@handler("GetRegionalBrief")
def regional_brief(ctx: Context, request: dict) -> ProductResult:
    region_id = str(request.get("region_id") or request.get("regionId") or "")
    region = REGIONS.get(region_id, {"label": region_id, "countries": ()})
    evidence = []
    for iso2 in region["countries"]:
        evidence.extend(_evidence(ctx, iso2)[:3])
    method = "Weekly-style brief text is requested from the configured model over stored events in the region. No brief is drafted without a model."
    payload, provider, model, gap = _complete(
        ctx,
        "brief",
        "Return JSON with situationRecap, keyDevelopments (array of strings), riskOutlook, regimeTrajectory.",
        json.dumps({"regionId": region_id, "evidence": evidence, "periodEnd": ctx.day}),
    )
    if payload is None:
        return ProductResult(
            "GetRegionalBrief",
            NEEDS_AI,
            method,
            {"brief": None},
            gap,
            "needs AI config",
        )
    brief = {
        "regionId": region_id,
        "generatedAt": ctx.now,
        "periodStart": ctx.day,
        "periodEnd": ctx.day,
        "provider": provider,
        "model": model,
        "situationRecap": payload.get("situationRecap") or payload.get("brief") or "",
        "keyDevelopments": payload.get("keyDevelopments") or [],
        "riskOutlook": payload.get("riskOutlook") or "",
        "regimeTrajectory": payload.get("regimeTrajectory") or "",
    }
    return ProductResult("GetRegionalBrief", IMPLEMENTED, method, {"brief": brief}, "", region_id or "brief", provider, model)


@handler("GetRegionalSnapshot")
def regional_snapshot(ctx: Context, request: dict) -> ProductResult:
    region_id = str(request.get("region_id") or request.get("regionId") or "east-asia")
    region = REGIONS.get(region_id, {"label": region_id, "countries": ()})
    evidence = []
    for iso2 in region["countries"]:
        evidence.extend(_evidence(ctx, iso2)[:2])
    flights = ctx.store.latest_value("signal:military_flights")
    quakes = ctx.store.latest_value("signal:earthquakes")
    snapshot = {
        "regionId": region_id,
        "generatedAt": ctx.now,
        "actors": list(region["countries"]),
        "evidence": evidence,
        "mobility": {"militaryFlightSample": flights},
        "triggers": {"earthquakeSample": quakes},
        "balance": None,
        "leverageEdges": [],
        "scenarioSets": [],
        "transmissionPaths": [],
        "regime": _latest_regime(ctx, region_id),
        "narrative": None,
        "meta": {"narrative": "needs_ai_config", "bucket": "6h-local"},
    }
    method = (
        "Structured fields are counts and event lines from stored snapshots, bucketed at run time rather than on a hosted 6-hour clock. "
        "The narrative sentence is requested from the configured model and is left null when AI is not configured."
    )
    payload, provider, model, gap = _complete(
        ctx,
        "snapshot",
        "Return JSON with a narrative string of at most 80 words, using only the supplied snapshot fields.",
        json.dumps({key: snapshot[key] for key in ("regionId", "evidence", "mobility", "triggers", "regime")}),
    )
    if payload and str(payload.get("narrative") or "").strip():
        snapshot["narrative"] = payload["narrative"]
        snapshot["meta"]["narrative"] = "model"
        return ProductResult("GetRegionalSnapshot", IMPLEMENTED, method, {"snapshot": snapshot}, "", region_id, provider, model)
    return ProductResult("GetRegionalSnapshot", NEEDS_AI, method, {"snapshot": snapshot}, gap or "narrative was empty", "structured snapshot stored; narrative needs AI config")


@handler("SearchIntelHistory")
def search_history(ctx: Context, request: dict) -> ProductResult:
    return _semantic(ctx, request, "SearchIntelHistory", str(request.get("query") or ""))


@handler("GetSimilarEvents")
def similar_events(ctx: Context, request: dict) -> ProductResult:
    situation = str(request.get("situation") or "")
    result = _semantic(ctx, request, "GetSimilarEvents", situation)
    result.body["situation"] = situation
    return result


def _semantic(ctx: Context, request: dict, operation_id: str, text: str) -> ProductResult:
    method = (
        "Embeds the query and stored event titles with the configured embedding model, then ranks by cosine similarity. "
        "Lexical search is not substituted. If embeddings are not configured, no ranking is returned."
    )
    gap = ctx.ai.embedding_gap()
    if gap or not text.strip():
        body = {"query": text, "records": [], "partial": False, "upstreamUnavailable": False}
        return ProductResult(operation_id, NEEDS_AI, method, body, gap or "query text is required", "needs embedding config")
    try:
        _backfill_embeddings(ctx)
        query_vector, provider, model = ctx.ai.embed([text])
    except AIError as exc:
        return ProductResult(operation_id, NEEDS_AI, method, {"query": text, "records": [], "partial": False, "upstreamUnavailable": False}, str(exc), "embedding call failed")
    limit = int(request.get("limit") or 8)
    country = str(request.get("country") or "").upper()
    domain = str(request.get("domain") or "")
    ranked = []
    for row in ctx.store.embedded_events():
        if country and row["country"] and row["country"] != country:
            continue
        if domain and row["domain"] != domain:
            continue
        vector = json.loads(row["embedding"])
        score = cosine(query_vector[0], vector)
        ranked.append((score, row))
    ranked.sort(key=lambda item: item[0], reverse=True)
    records = [_record(row, round(score, 4)) for score, row in ranked[:limit]]
    ctx.store.commit()
    return ProductResult(
        operation_id,
        IMPLEMENTED,
        method,
        {"query": text, "records": records, "partial": False, "upstreamUnavailable": False},
        "",
        f"{len(records)} records",
        provider,
        model,
    )


@handler("GetIntelTimeline")
def timeline(ctx: Context, request: dict) -> ProductResult:
    country = str(request.get("country") or "").upper()
    domain = str(request.get("domain") or "")
    rows = ctx.store.list_events(domain=domain, country=country, limit=int(request.get("limit") or 50))
    return ProductResult(
        "GetIntelTimeline",
        IMPLEMENTED,
        "Newest-first list of events ingested from stored snapshots. This is not an embedding search.",
        {"records": [_record(row) for row in rows], "nextCursor": "", "partial": True, "upstreamUnavailable": False},
        "partial is true because snapshot samples are truncated.",
        f"{len(rows)} records",
    )


@handler("GetCountryCoverage")
def country_coverage(ctx: Context, request: dict) -> ProductResult:
    iso2 = str(request.get("country_code") or request.get("countryCode") or "").upper()
    headlines = []
    events = []
    for row in _events(ctx, 300):
        if not _matches_country(row, iso2):
            continue
        if row["domain"] == "news":
            headlines.append({"title": row["title"], "url": row["url"], "source": row["source"], "publishedAt": row["occurred_at"], "publishedAtMs": "", "threat": ""})
        events.append({"label": row["title"], "lane": row["domain"], "occurredAt": row["occurred_at"], "origin": row["source"], "severity": "", "source": row["source"], "timestampMs": ""})
    return ProductResult(
        "GetCountryCoverage",
        IMPLEMENTED,
        "Joins stored news and other events whose country code or title matches the requested country. Threat labels are left blank because they are not classified without the AI client.",
        {
            "countryCode": iso2,
            "countryName": country_name(iso2),
            "containment": "snapshot_sample",
            "degraded": False,
            "events": events[:40],
            "headlines": headlines[:40],
            "generatedAt": ctx.now,
            "sources": [{"source": "snapshots", "state": "truncated_sample", "contributed": True, "detail": "preview rows only", "fetchedAt": ctx.ingested.retrieved_on, "ageSeconds": None}],
            "windowHours": request.get("window_hours") or 0,
        },
        "",
        f"{iso2}: {len(headlines)} headlines",
    )


@handler("GetCountrySignalObservations")
def signal_observations(ctx: Context, request: dict) -> ProductResult:
    iso2 = str(request.get("country_code") or "").upper()
    family = str(request.get("family") or "news")
    rows = [ _record(row) for row in _events(ctx, 200) if _matches_country(row, iso2) and (family == "all" or row["domain"] == family or (family == "news" and row["domain"] == "news")) ]
    return ProductResult(
        "GetCountrySignalObservations",
        IMPLEMENTED,
        "Reads one stored event family for a country. The coverage clock is the snapshot day, not a hosted panel clock. Flight pages are not copied from adsb.",
        {
            "countryCode": iso2,
            "family": family,
            "flightPage": None,
            "outcomeJson": json.dumps({"records": rows[:30], "coverageClock": ctx.ingested.retrieved_on}),
            "windowIndex": request.get("window_index"),
        },
        "",
        f"{family}: {len(rows)}",
    )


@handler("GetCountryHistory")
def country_history(ctx: Context, request: dict) -> ProductResult:
    country = str(request.get("country") or request.get("country_code") or "US").upper()
    points = []
    for row in ctx.store.country_points(country):
        points.append(
            {
                "date": row["observed_on"],
                "capturedAt": row["observed_on"],
                "cii": row["cii"],
                "resilience": row["resilience"],
                "ciiVersionBreak": "local-cii-1",
                "resilienceVersionBreak": "local-resilience-1",
                "keySignals": json.loads(row["signals_json"]),
                "topEvents": [],
            }
        )
    return ProductResult(
        "GetCountryHistory",
        IMPLEMENTED,
        "Each products run stores one point per reference country. cii is 12 points per stored event that names the country, capped at 100. "
        "resilience is the US debt-to-GDP proxy when both series exist, and null otherwise. Neither series is a WorldMonitor CII or resilience score.",
        {
            "country": country,
            "points": points,
            "fetchedAt": ctx.now,
            "requestedDays": request.get("days"),
            "returnedDays": len(points),
            "effectiveDays": len(points),
            "allowedDays": len(points),
            "stale": False,
            "upstreamUnavailable": False,
        },
        "",
        _history_headline(country, points),
    )


def _history_headline(country: str, points: list) -> str:
    if not points:
        return f"{country} 0 points"
    last = points[-1]
    parts = [f"{country} {len(points)} point" + ("" if len(points) == 1 else "s")]
    if last.get("cii") is not None:
        parts.append(f"cii {last['cii']:g}")
    if last.get("resilience") is not None:
        parts.append(f"resilience {last['resilience']:g}")
    return ", ".join(parts)


@handler("GetRegimeHistory")
def regime_history(ctx: Context, request: dict) -> ProductResult:
    region_id = str(request.get("region_id") or "")
    transitions = []
    for row in ctx.store.regime_transitions(region_id):
        transitions.append(
            {
                "regionId": row["region_id"],
                "previousLabel": row["previous_label"],
                "label": row["label"],
                "transitionedAt": row["transitioned_at"],
                "transitionDriver": row["driver"],
                "snapshotId": "",
            }
        )
    return ProductResult(
        "GetRegimeHistory",
        IMPLEMENTED,
        "Transitions are changes in this module's own region label (quiet, watch, stressed) between products runs, based on how many stored events name the region's countries. "
        "They are not a political regime ledger, and none are invented for the first observation of a region.",
        {"transitions": transitions},
        "",
        f"{len(transitions)} transitions",
    )


@handler("GetChinaDecisionSignals")
def china_signals(ctx: Context, request: dict) -> ProductResult:
    markets = []
    headlines = []
    for row in _events(ctx, 300):
        text = row["title"].lower()
        if "china" in text or "chinese" in text or "xi " in text or text.startswith("xi"):
            item = {"title": row["title"], "source": row["source"], "url": row["url"], "domain": row["domain"]}
            if row["domain"] == "market":
                markets.append(item)
            else:
                headlines.append(item)
    payload = {
        "domains": {
            "predictionMarkets": {"items": markets, "provenance": "ListPredictionMarkets snapshot"},
            "headlines": {"items": headlines, "provenance": "stored news snapshots"},
            "chokepoints": {"note": "See GetChinaCorridorControlTowers for counts. This payload does not add a second score."},
        }
    }
    return ProductResult(
        "GetChinaDecisionSignals",
        IMPLEMENTED,
        "Groups stored headlines and prediction-market questions that mention China. Domains keep their source. No parity score is computed.",
        {"generatedAt": ctx.now, "payloadJson": json.dumps(payload), "upstreamUnavailable": False},
        "",
        f"{len(headlines)} headlines, {len(markets)} markets",
    )


@handler("ListCrossSourceSignals")
def cross_signals(ctx: Context, request: dict) -> ProductResult:
    signals = []
    gps_points = [(day, value) for day, value in ctx.store.observations("gps:bad_aircraft") if day <= ctx.day]
    if len(gps_points) >= 3:
        history = sorted(value for _, value in gps_points[:-1])
        median = history[len(history) // 2]
        latest = gps_points[-1][1]
        if median and latest >= 1.5 * median:
            signals.append(_signal("gps", "high", 70, f"Latest GPS bad-aircraft count {latest} is at least 1.5 times the median of earlier stored days ({median}).", "global"))
    quakes = [row for row in _events(ctx, 100) if row["domain"] == "disaster"]
    strong = [row for row in quakes if _magnitude(row["title"]) >= 6]
    if strong:
        signals.append(_signal("earthquake", "high", 80, strong[0]["title"], "global"))
    elif quakes:
        signals.append(_signal("earthquake", "info", 25, f"{len(quakes)} stored earthquake rows in the sample.", "global"))
    change = ctx.store.latest_value("crypto:btc:market_cap_change_24h")
    if change is not None and change <= -5:
        signals.append(_signal("crypto", "medium", 55, f"Stored BTC market-cap change is {change} percent.", "global"))
    news = ctx.store.latest_value("signal:gdelt_articles")
    if news:
        signals.append(_signal("news", "info", min(40, news * 5), f"Stored GDELT sample length is {news}. The sample is truncated.", "global"))
    return ProductResult(
        "ListCrossSourceSignals",
        IMPLEMENTED,
        "Ranks GPS, earthquake, crypto, and news signals from stored snapshots. "
        "GPS alerts only when the latest bad-aircraft count is at least 1.5 times the median of earlier days. "
        "Crypto alerts only when the stored market-cap change is -5 percent or worse. "
        "News volume is informational because the snapshot is a short preview.",
        {"signals": signals, "compositeCount": len(signals), "evaluatedAt": ctx.now},
        "",
        f"{len(signals)} signals",
        inputs=["ListGpsInterference", "ListEarthquakes", "ListCryptoQuotes", "ListNewsPool"],
    )


def _backfill_embeddings(ctx: Context) -> None:
    pending = ctx.store.events_for_embedding(limit=200)
    if not pending:
        return
    texts = [f"{row['title']} {row['summary']}" for row in pending]
    vectors, provider, model = ctx.ai.embed(texts)
    for row, vector in zip(pending, vectors):
        ctx.store.set_embedding(row["id"], vector, provider, model)


def _summary_key(request: dict) -> str:
    payload = {
        "headlines": request.get("headlines") or [],
        "bodies": request.get("bodies") or [],
        "lang": request.get("lang") or "",
        "mode": request.get("mode") or "",
    }
    return "summary:" + hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()


def _evidence(ctx: Context, iso2: str) -> list[dict]:
    found = []
    for row in _events(ctx, 200):
        if not _matches_country(row, iso2):
            continue
        found.append({"id": str(row["id"]), "kind": row["domain"], "label": row["title"], "factText": row["title"], "url": row["url"], "asOf": row["occurred_at"], "value": None})
    return found[:12]


def _sources(ctx: Context, iso2: str) -> list[dict]:
    return [{"title": item["label"], "url": item["url"], "source": item["kind"], "publishedAt": item["asOf"]} for item in _evidence(ctx, iso2)]


def _matches_country(row, iso2: str) -> bool:
    if not iso2:
        return True
    if row["country"] == iso2:
        return True
    name = country_name(iso2).lower()
    return bool(name) and name in row["title"].lower()


def _latest_regime(ctx: Context, region_id: str) -> str:
    row = ctx.store.conn.execute(
        "SELECT label FROM regime_labels WHERE region_id = ? ORDER BY observed_on DESC LIMIT 1",
        (region_id,),
    ).fetchone()
    return row["label"] if row else "quiet"


def _signal(kind: str, severity: str, score: float, summary: str, theater: str) -> dict:
    return {
        "id": f"local-{kind}",
        "type": kind,
        "severity": severity,
        "severityScore": score,
        "summary": summary,
        "theater": theater,
        "contributingTypes": [kind],
        "signalCount": 1,
        "detectedAt": "",
    }


def _magnitude(title: str) -> float:
    if "M" not in title:
        return 0
    try:
        return float(title.split("M", 1)[1].split()[0])
    except (IndexError, ValueError):
        return 0

