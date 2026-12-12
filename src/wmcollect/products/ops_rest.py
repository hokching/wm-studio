"""Forecast, scenario, resilience, scorecard, temporal, military, and imagery analogues."""

from __future__ import annotations

import json
import random

from wmcollect.products.context import Context
from wmcollect.products.formulas import debt_to_gdp_resilience, score_to_band, zscore
from wmcollect.products.ops_supply import energy_shock
from wmcollect.products.reference import BLOCS, EXPOSURE, FIVE_FACTORS, SCENARIOS, country_name
from wmcollect.products.registry import handler
from wmcollect.products.result import ProductResult
from wmcollect.products.status import IMPLEMENTED, PROXY

_TEMPORAL_SERIES = {
    "gdelt_articles": "signal:gdelt_articles",
    "earthquakes": "signal:earthquakes",
    "military_flights": "signal:military_flights",
    "gps_bad_aircraft": "gps:bad_aircraft",
}
_RESILIENCE_METHOD = (
    "local-resilience-1. The macro domain for the United States is clip(100 - max(0, debt/GDP - 0.6) / 1.2 * 100, 0, 100), "
    "using the stored Treasury debt total and World Bank NY.GDP.MKTP.CD. Other domains are omitted rather than filled from a global index. "
    "The FAO Food Price Index is not assigned as a country's food score. "
    "This is not a WorldMonitor resilience score and not INFORM."
)
_FACTOR_METHOD = (
    "Each pillar is a 0-100 warehouse series named pillar:<factor> for that country, mapped to a 1-5 band "
    "(5 at 80 or above, 4 at 60, 3 at 40, 2 at 20, else 1). "
    "Global FAO, US debt, and population size are not reused as pillar scores. "
    "SIPRI defense files are blocked on the fetch path and are not downloaded here. "
    "When no pillar series is stored, the scorecard is unavailable and no 1-5 number is emitted."
)


def _temporal_row(ctx: Context, signal_type: str) -> dict:
    series_id = _TEMPORAL_SERIES[signal_type]
    points = [(day, value) for day, value in ctx.store.observations(series_id) if day <= ctx.day]
    current = points[-1][1] if points else None
    history = [value for day, value in points[:-1]]
    zed, baseline, learning = zscore(current or 0, history) if current is not None else (None, None, True)
    if len(history) < 8:
        learning = True
        zed = None
    anomaly = bool(not learning and zed is not None and abs(zed) >= 2)
    return {
        "type": signal_type,
        "region": "",
        "current": current,
        "baseline": baseline,
        "z": zed,
        "anomaly": anomaly,
        "learning": learning or current is None,
        "sampleCount": len(history),
        "samplesNeeded": 8,
    }


@handler("GetTemporalBaseline")
def temporal_baseline(ctx: Context, request: dict) -> ProductResult:
    signal_type = str(request.get("type") or "gdelt_articles")
    method = (
        "Compares the latest stored count with the mean and population standard deviation of earlier days of the same series. "
        "A z-score is withheld until 8 earlier days exist (learning). An anomaly flag requires |z| >= 2 after that. "
        "Same-weekday baselines are not claimed from shorter samples. "
        "The February 2022 GPS file head is not an earlier window for the December 2026 tail, because the snapshot omitted the days in between."
    )
    if signal_type not in _TEMPORAL_SERIES:
        return ProductResult(
            "GetTemporalBaseline",
            IMPLEMENTED,
            method,
            {"anomaly": None, "baseline": None, "error": f"unknown type {signal_type}", "learning": True, "sampleCount": 0, "samplesNeeded": 8},
            "Known types: " + ", ".join(_TEMPORAL_SERIES),
            "unknown type",
        )
    row = _temporal_row(ctx, signal_type)
    count = request.get("count")
    if count is not None:
        try:
            row["current"] = float(count)
        except (TypeError, ValueError):
            pass
    return ProductResult(
        "GetTemporalBaseline",
        IMPLEMENTED,
        method,
        {"anomaly": row["anomaly"], "baseline": row["baseline"], "error": "", "learning": row["learning"], "sampleCount": row["sampleCount"], "samplesNeeded": 8, "z": row["z"], "current": row["current"]},
        "",
        _baseline_headline(signal_type, row),
    )


@handler("ListTemporalAnomalies")
def temporal_anomalies(ctx: Context, request: dict) -> ProductResult:
    rows = [_temporal_row(ctx, signal_type) for signal_type in _TEMPORAL_SERIES]
    anomalies = [row for row in rows if row["anomaly"]]
    return ProductResult(
        "ListTemporalAnomalies",
        IMPLEMENTED,
        "Same z-score rule as GetTemporalBaseline, applied to GDELT article counts, earthquakes, military-flight sample counts, and GPS bad-aircraft counts.",
        {"anomalies": anomalies, "computedAt": ctx.now, "trackedTypes": list(_TEMPORAL_SERIES)},
        "Satellite-fire counts are not in the stored snapshots, so they are not a tracked type. "
        "The February 2022 GPS file head is not used: the snapshot omitted the days between that head and the December 2026 tail.",
        _anomaly_headline(anomalies, rows),
    )


@handler("GetResilienceScore")
def resilience_score(ctx: Context, request: dict) -> ProductResult:
    iso2 = str(request.get("countryCode") or request.get("country_code") or "US").upper()
    macro = _macro_resilience(ctx, iso2)
    domains = [
        {"id": "macro", "score": macro, "weight": 1, "imputed": macro is None},
        {"id": "food", "score": None, "weight": 0, "imputed": True},
        {"id": "hazard", "score": None, "weight": 0, "imputed": True},
        {"id": "displacement", "score": None, "weight": 0, "imputed": True},
    ]
    scored = [domain for domain in domains if domain["score"] is not None]
    overall = scored[0]["score"] if len(scored) == 1 else None
    return ProductResult(
        "GetResilienceScore",
        PROXY if overall is not None else IMPLEMENTED,
        _RESILIENCE_METHOD,
        {
            "countryCode": iso2,
            "overallScore": overall,
            "level": _level(overall),
            "domains": domains,
            "pillars": [],
            "trend": "unknown",
            "change30d": None,
            "baselineScore": overall,
            "stressScore": None,
            "stressFactor": None,
            "lowConfidence": True,
            "imputationShare": round(1 - (len(scored) / len(domains)), 2),
            "headlineEligible": False,
            "dataVersion": "local-resilience-1",
            "schemaVersion": "local-1",
            "scoreInterval": None,
        },
        "Only the US macro domain can be scored from the stored debt and GDP snapshots.",
        "no country-specific domain" if overall is None else f"{iso2} macro {overall}",
        inputs=["GetNationalDebt", "ListWorldBankIndicators"],
    )


@handler("GetResilienceIndicators")
def resilience_indicators(ctx: Context, request: dict) -> ProductResult:
    iso2 = str(request.get("countryCode") or "US").upper()
    macro = _macro_resilience(ctx, iso2)
    debt = ctx.store.latest_value("treasury:total_public_debt") if iso2 == "US" else None
    gdp = ctx.store.latest_value("worldbank:NY.GDP.MKTP.CD", "US") if iso2 == "US" else None
    indicators = []
    if debt is not None and gdp is not None:
        indicators.append({"id": "debt_to_gdp", "value": round(debt / gdp, 3), "score": macro, "source": "treasury total public debt / World Bank NY.GDP.MKTP.CD"})
    return ProductResult(
        "GetResilienceIndicators",
        PROXY if indicators else IMPLEMENTED,
        _RESILIENCE_METHOD,
        {
            "countryCode": iso2,
            "indicators": indicators,
            "dimensions": ["macro"],
            "formula": "clip(100 - max(0, debt/GDP - 0.6) / 1.2 * 100, 0, 100)",
            "methodology": "local-resilience-1",
            "dataVersion": "local-resilience-1",
            "schemaVersion": "local-1",
            "constructVersions": {"macro": "debt-gdp-1"},
        },
        "",
        f"{len(indicators)} indicators",
    )


@handler("GetResilienceRanking")
def resilience_ranking(ctx: Context, request: dict) -> ProductResult:
    items = []
    for iso2 in sorted(set(EXPOSURE) | {"US"}):
        score = _macro_resilience(ctx, iso2)
        if score is None:
            continue
        items.append({"countryCode": iso2, "country": country_name(iso2), "overallScore": score, "lowConfidence": True, "level": _level(score)})
    items.sort(key=lambda item: item["overallScore"], reverse=True)
    return ProductResult(
        "GetResilienceRanking",
        PROXY if items else IMPLEMENTED,
        _RESILIENCE_METHOD + " Countries without a scored domain are left off the ranking.",
        {
            "items": items,
            "scored": len(items),
            "total": len(EXPOSURE),
            "coverage": round(len(items) / max(len(EXPOSURE), 1), 3),
            "partial": True,
            "greyedOut": [iso2 for iso2 in sorted(EXPOSURE) if _macro_resilience(ctx, iso2) is None],
            "fetchedAt": ctx.now,
        },
        "",
        f"{len(items)} scored",
    )


@handler("GetResilienceRuntimeManifest")
def resilience_manifest(ctx: Context, request: dict) -> ProductResult:
    return ProductResult(
        "GetResilienceRuntimeManifest",
        IMPLEMENTED,
        "Publishes this module's formula tag and domain list. It is not WorldMonitor's deployed manifest.",
        {
            "manifestVersion": "local-resilience-1",
            "formulaTag": "local-resilience-1",
            "generatedAt": ctx.now,
            "dataVersion": "warehouse",
            "constructVersions": {"macro": "debt-gdp-1"},
            "flags": {"worldmonitorFormula": False},
            "cache": "sqlite",
            "rankingCache": "computed each run",
            "intervals": {"history": "one point per products run"},
            "deployedCommitSha": None,
            "vercelEnv": None,
        },
        "",
        "local-resilience-1",
    )


@handler("GetFiveFactorScorecard")
def five_factor(ctx: Context, request: dict) -> ProductResult:
    iso2 = str(request.get("countryCode") or "").upper()
    return ProductResult("GetFiveFactorScorecard", *_factor_body(ctx, iso2)[1:], )


def _factor_status_and_card(ctx: Context, iso2: str) -> tuple[str, dict, str]:
    pillars = []
    scored = 0
    for factor in FIVE_FACTORS:
        value = ctx.store.latest_value(f"pillar:{factor}", iso2)
        band = None if value is None else score_to_band(value)
        if band is not None:
            scored += 1
        pillars.append({"factor": factor, "score": band, "input": value, "coverage": value is not None})
    unavailable = scored == 0
    card = {
        "countryCode": iso2,
        "country": country_name(iso2),
        "pillars": pillars,
        "methodologyVersion": "local-five-factor-1",
    }
    headline = "no scores emitted" if unavailable else f"{iso2} scored {scored} pillars"
    return ("implemented" if not unavailable else "implemented"), card, headline


@handler("ListFiveFactorScorecards")
def list_factors(ctx: Context, request: dict) -> ProductResult:
    cards = []
    any_scored = False
    for iso2 in sorted(EXPOSURE):
        _, card, _ = _factor_status_and_card(ctx, iso2)
        if any(pillar["score"] is not None for pillar in card["pillars"]):
            any_scored = True
        cards.append(card)
    return ProductResult(
        "ListFiveFactorScorecards",
        IMPLEMENTED,
        _FACTOR_METHOD,
        {
            "scorecards": cards,
            "computedAt": ctx.now,
            "methodologyVersion": "local-five-factor-1",
            "unavailable": not any_scored,
            "unavailableReason": "" if any_scored else "no pillar:<factor> observations are stored for these countries",
        },
        "No 1-5 scores are filled from FAO, GDP, or population.",
        "scores emitted" if any_scored else "no scores emitted",
    )


@handler("GetBlocScorecard")
def bloc_scorecard(ctx: Context, request: dict) -> ProductResult:
    preset = str(request.get("preset") or "")
    members = request.get("members") or list(BLOCS.get(preset, ()))
    if isinstance(members, str):
        members = [members]
    included = []
    excluded = []
    for iso2 in members:
        _, card, _ = _factor_status_and_card(ctx, str(iso2).upper())
        if any(pillar["score"] is not None for pillar in card["pillars"]):
            included.append(card)
        else:
            excluded.append(str(iso2).upper())
    unavailable = not included
    return ProductResult(
        "GetBlocScorecard",
        IMPLEMENTED,
        _FACTOR_METHOD + " Presets are local samples (east-asia-sample, gulf-sample, europe-sample), not WorldMonitor blocs.",
        {
            "scorecard": {"preset": preset, "members": included, "excluded": excluded},
            "unavailable": unavailable,
            "unavailableReason": "" if not unavailable else "no member had a stored pillar series",
        },
        "",
        "no scores emitted" if unavailable else f"{len(included)} members",
    )


def _factor_body(ctx: Context, iso2: str):
    _, card, headline = _factor_status_and_card(ctx, iso2)
    unavailable = all(pillar["score"] is None for pillar in card["pillars"])
    return (
        "GetFiveFactorScorecard",
        IMPLEMENTED,
        _FACTOR_METHOD,
        {"scorecard": card, "unavailable": unavailable, "unavailableReason": "" if not unavailable else "no pillar series stored for this country"},
        "No 1-5 scores are filled from FAO, GDP, or population.",
        headline,
    )


@handler("GetForecasts")
def forecasts(ctx: Context, request: dict) -> ProductResult:
    rows = []
    for row in ctx.store.forecasts():
        if row["probability"] is None:
            continue
        if request.get("domain") and row["domain"] != request.get("domain"):
            continue
        if request.get("region") and row["region"] != request.get("region"):
            continue
        rows.append(
            {
                "id": row["id"],
                "title": row["title"],
                "domain": row["domain"],
                "region": row["region"],
                "probability": row["probability"],
                "url": row["url"],
                "origin": "stored_prediction_market" if row["domain"] == "prediction_market" else "warehouse",
            }
        )
    return ProductResult(
        "GetForecasts",
        PROXY if rows else IMPLEMENTED,
        "Returns stored probabilities. Prediction-market prices are copied only when the snapshot still contains a numeric probability. "
        "The archived Polymarket sample omitted outcomePrices, so those markets are not assigned a probability. "
        "The stored Metaculus questions also omit their probability fields. "
        "These are not WorldMonitor generated forecasts.",
        {"forecasts": rows, "generatedAt": ctx.now, "degraded": False, "error": "", "stale": False},
        "",
        _forecast_headline(ctx, rows),
    )


@handler("GetForecastScorecard")
def forecast_scorecard(ctx: Context, request: dict) -> ProductResult:
    rows = ctx.store.forecasts()
    resolved = [row for row in rows if row["resolved"] and row["outcome"] is not None and row["probability"] is not None]
    brier = None
    if resolved:
        brier = round(sum((row["probability"] - row["outcome"]) ** 2 for row in resolved) / len(resolved), 4)
    return ProductResult(
        "GetForecastScorecard",
        IMPLEMENTED,
        "Brier score of warehouse forecasts that have both a stored probability and a stored 0/1 outcome. "
        "An empty scorecard is healthy emptiness, not a filled accuracy number. No outcomes are inferred.",
        {
            "generatedAt": ctx.now,
            "schemaVersion": "local-scorecard-1",
            "degraded": False,
            "stale": False,
            "error": "",
            "overall": None if brier is None else {"brier": brier, "n": len(resolved)},
            "totals": {"stored": len(rows), "resolved": len(resolved)},
            "methodology": "brier = mean((probability - outcome)^2)",
            "byDomain": [],
            "byGenerationOrigin": [],
            "calibration": None,
            "familyOutcomes": [],
            "funnel": None,
            "marketAlerts": [],
            "publishedByDomain": [],
            "receipts": [],
            "rollingWindowDays": None,
            "skill": None,
            "uncertainty": None,
            "underAudit": False,
            "vsMarketSkill": None,
        },
        "",
        f"no resolved forecasts; {len(rows)} stored probabilities" if brier is None else f"brier {brier}",
    )


@handler("TriggerSimulation")
def trigger_simulation(ctx: Context, request: dict) -> ProductResult:
    run_id = ctx.store.next_id("sim")
    package, outcome = _simulate(ctx, run_id)
    ctx.store.save_simulation(run_id, package, outcome, ctx.now)
    ctx.store.commit()
    return ProductResult(
        "TriggerSimulation",
        IMPLEMENTED,
        "Draws 200 Bernoulli samples from each stored probability with a seeded RNG (seed is the run id). "
        "There is no hosted queue; the run finishes in process. Markets without a stored probability are excluded.",
        {"runId": run_id, "queued": True, "reason": "ran locally in process", "pkgFingerprint": str(len(package["forecasts"]))},
        "",
        run_id if package["forecasts"] else f"{run_id}; no draws",
    )


@handler("GetSimulationPackage")
def simulation_package(ctx: Context, request: dict) -> ProductResult:
    row = ctx.store.simulation(str(request.get("runId") or ""))
    if row is None:
        return ProductResult(
            "GetSimulationPackage",
            IMPLEMENTED,
            "Reads a simulation package stored by TriggerSimulation.",
            {"found": False, "runId": request.get("runId") or "", "generatedAt": ctx.now, "note": "no local simulation stored", "schemaVersion": "local-sim-1", "theaterCount": 0, "error": ""},
            "",
            "none stored",
        )
    package = json.loads(row["package_json"])
    note = ""
    if request.get("runId") and request.get("runId") != row["run_id"]:
        note = "The requested runId was not stored; the latest local run is not substituted."
        return ProductResult(
            "GetSimulationPackage",
            IMPLEMENTED,
            "Reads a simulation package stored by TriggerSimulation.",
            {"found": False, "runId": request.get("runId"), "generatedAt": ctx.now, "note": note, "schemaVersion": "local-sim-1", "theaterCount": 0, "error": ""},
            "",
            "runId not stored",
        )
    return ProductResult(
        "GetSimulationPackage",
        IMPLEMENTED,
        "Reads a simulation package stored by TriggerSimulation.",
        {"found": True, "runId": row["run_id"], "generatedAt": row["created_at"], "note": package.get("note") or "", "schemaVersion": "local-sim-1", "theaterCount": package.get("theaterCount") or 0, "error": "", "forecasts": package.get("forecasts") or []},
        "",
        row["run_id"] if package.get("forecasts") else f"{row['run_id']}; no forecasts",
    )


@handler("GetSimulationOutcome")
def simulation_outcome(ctx: Context, request: dict) -> ProductResult:
    wanted = str(request.get("runId") or "")
    row = ctx.store.simulation(wanted)
    if row is None or (wanted and row["run_id"] != wanted):
        return ProductResult(
            "GetSimulationOutcome",
            IMPLEMENTED,
            "Reads an outcome stored by TriggerSimulation.",
            {"found": False, "runId": wanted, "processing": False, "note": "no matching local run", "generatedAt": ctx.now, "schemaVersion": "local-sim-1", "theaterCount": 0, "eligibleTheaterCount": 0, "failedTheaterCount": 0, "allTheatersFailed": False, "completionStatus": "absent", "theaterSummariesJson": "[]", "error": ""},
            "",
            "none stored",
        )
    outcome = json.loads(row["outcome_json"])
    return ProductResult(
        "GetSimulationOutcome",
        IMPLEMENTED,
        "Reads an outcome stored by TriggerSimulation. The mean of Bernoulli draws is reported per stored forecast.",
        {"found": True, "runId": row["run_id"], "processing": False, "note": outcome.get("note") or "", "generatedAt": row["created_at"], "schemaVersion": "local-sim-1", **outcome},
        "",
        row["run_id"] if outcome.get("completionStatus") == "done" else f"{row['run_id']}; {outcome.get('completionStatus') or 'empty'}",
    )


def _forecast_headline(ctx: Context, rows: list) -> str:
    if rows:
        return f"{len(rows)} probabilities"
    questions = ctx.store.list_events(domain="market", limit=100)
    return f"0 probabilities; {len(questions)} stored questions had no numeric price"


def _baseline_headline(signal_type: str, row: dict) -> str:
    current = "none" if row["current"] is None else f"{row['current']:g}"
    if row["learning"]:
        return f"learning; {signal_type} current {current}, {row['sampleCount']} earlier days (need 8)"
    return f"z={row['z']}"


def _anomaly_headline(anomalies: list, rows: list) -> str:
    if anomalies:
        return f"{len(anomalies)} anomalies"
    detail = ", ".join(f"{row['type']} {row['sampleCount']} earlier" for row in rows)
    return f"0 anomalies; {detail}"


def _simulate(ctx: Context, seed: str) -> tuple[dict, dict]:
    forecasts = [
        {"id": row["id"], "title": row["title"], "probability": row["probability"], "region": row["region"] or "unspecified"}
        for row in ctx.store.forecasts()
        if row["probability"] is not None
    ]
    note = "" if forecasts else "No stored probabilities, so no draws were made."
    package = {"forecasts": forecasts, "theaterCount": len({item["region"] for item in forecasts}), "note": note}
    if not forecasts:
        outcome = {
            "completionStatus": "empty",
            "theaterCount": 0,
            "eligibleTheaterCount": 0,
            "failedTheaterCount": 0,
            "allTheatersFailed": False,
            "theaterSummariesJson": "[]",
            "error": "",
            "note": note,
        }
        return package, outcome
    rng = random.Random(seed)
    summaries = []
    for item in forecasts:
        draws = [1 if rng.random() < item["probability"] else 0 for _ in range(200)]
        summaries.append({"id": item["id"], "title": item["title"], "mean": round(sum(draws) / len(draws), 4), "draws": 200})
    outcome = {
        "completionStatus": "done",
        "theaterCount": package["theaterCount"],
        "eligibleTheaterCount": package["theaterCount"],
        "failedTheaterCount": 0,
        "allTheatersFailed": False,
        "theaterSummariesJson": json.dumps(summaries),
        "error": "",
        "note": "Seeded Bernoulli draws. Not a WorldMonitor simulation.",
    }
    return package, outcome


@handler("ListScenarioTemplates")
def scenario_templates(ctx: Context, request: dict) -> ProductResult:
    return ProductResult(
        "ListScenarioTemplates",
        IMPLEMENTED,
        "Three local templates: Hormuz, Suez, and Malacca petroleum disruptions at a default 50 percent closure. These are not WorldMonitor template ids.",
        {"templates": [dict(item) for item in SCENARIOS]},
        "",
        f"{len(SCENARIOS)} templates",
    )


@handler("RunScenario")
def run_scenario(ctx: Context, request: dict) -> ProductResult:
    scenario_id = str(request.get("scenarioId") or "local-hormuz-closure")
    template = next((item for item in SCENARIOS if item["id"] == scenario_id), None)
    if template is None:
        job_id = ctx.store.next_id("job")
        ctx.store.save_job(job_id, scenario_id, "error", {"error": "unknown scenarioId"}, ctx.now)
        ctx.store.commit()
        return ProductResult("RunScenario", IMPLEMENTED, "Looks up a local template and runs ComputeEnergyShockScenario in process.", {"jobId": job_id, "status": "error", "statusUrl": ""}, "Unknown scenario id.", job_id)
    shock = energy_shock(
        ctx,
        {
            "iso2": request.get("iso2") or "JP",
            "chokepointId": template["chokepointId"],
            "disruptionPct": request.get("disruptionPct") or template["defaultDisruptionPct"],
        },
    )
    job_id = ctx.store.next_id("job")
    ctx.store.save_job(job_id, scenario_id, "done", shock.body, ctx.now)
    ctx.store.commit()
    loss = shock.body.get("crudeLossKbd")
    headline = job_id if loss is None else f"{job_id}; {shock.body.get('countryCode')} {shock.body.get('chokepointId')} loss {loss:g} kb/d"
    return ProductResult(
        "RunScenario",
        IMPLEMENTED,
        "Runs the local energy-shock arithmetic immediately and stores the job. There is no external scenario queue.",
        {"jobId": job_id, "status": "done", "statusUrl": f"local://scenario/{job_id}"},
        "",
        headline,
    )


@handler("GetScenarioStatus")
def scenario_status(ctx: Context, request: dict) -> ProductResult:
    job_id = str(request.get("jobId") or "")
    row = ctx.store.job(job_id) if job_id else ctx.store.conn.execute("SELECT * FROM scenario_jobs ORDER BY created_at DESC LIMIT 1").fetchone()
    if row is None:
        return ProductResult(
            "GetScenarioStatus",
            IMPLEMENTED,
            "Reads a job stored by RunScenario. An unknown id is pending because nothing was written.",
            {"status": "pending", "result": None, "error": ""},
            "",
            "pending",
        )
    result = json.loads(row["result_json"])
    loss = result.get("crudeLossKbd") if isinstance(result, dict) else None
    headline = row["status"] if loss is None else f"{row['status']}; loss {loss:g} kb/d"
    return ProductResult(
        "GetScenarioStatus",
        IMPLEMENTED,
        "Reads a job stored by RunScenario.",
        {"status": row["status"], "result": result, "error": ""},
        "",
        headline,
    )


@handler("GetTheaterPosture")
def theater(ctx: Context, request: dict) -> ProductResult:
    flights = ctx.store.latest_value("signal:military_flights")
    return ProductResult(
        "GetTheaterPosture",
        PROXY,
        "Reports the stored adsb.lol sample size. Positions in that sample are not assigned to a theater because coordinates were not used. "
        "postureLevel is unlocated. Vessel counts are null because no AIS sample is joined here. This is not a posture assessment.",
        {
            "theaters": [
                {
                    "theater": request.get("theater") or "unspecified",
                    "activeFlights": flights,
                    "trackedVessels": None,
                    "activeOperations": None,
                    "postureLevel": "unlocated",
                    "assessedAt": ctx.now,
                }
            ]
        },
        "Not a theater assessment.",
        f"flights in sample: {flights}",
        inputs=["ListMilitaryFlights"],
    )


@handler("GetCountryImageryEvidence")
def imagery_country(ctx: Context, request: dict) -> ProductResult:
    return ProductResult(
        "GetCountryImageryEvidence",
        IMPLEMENTED,
        "Would list watched sites whose stored scene coordinates fall in the country. "
        "The stored Sentinel-2 sample redacts centroid coordinates and keeps only part of the bounding box, so no site is assigned to a country and none are invented.",
        {
            "countryCode": str(request.get("country_code") or "").upper(),
            "asOf": ctx.now,
            "siteCount": 0,
            "confirmedFlagCount": 0,
            "sites": [],
            "stale": True,
        },
        "Imagery coordinates in the stored sample are not usable. A partial bounding box and an MGRS grid code are not turned into a point.",
        "no sites; centroid redacted",
        inputs=["SearchImagery"],
    )


@handler("GetWatchedSiteImagery")
def imagery_site(ctx: Context, request: dict) -> ProductResult:
    return ProductResult(
        "GetWatchedSiteImagery",
        IMPLEMENTED,
        "Looks up one watched site. No site registry is seeded, and the stored scene cannot be placed, so the image fields stay empty.",
        {
            "siteId": request.get("site_id") or "",
            "name": "",
            "lat": None,
            "lon": None,
            "latestImage": None,
            "nextPass": None,
            "waterExtent": None,
            "waterExtentUnavailable": True,
            "evaluatedAt": ctx.now,
            "stale": True,
        },
        "No watched-site coordinates are stored. The stored scene is not registered as a watched site.",
        "no scene; no site registry",
    )


def _macro_resilience(ctx: Context, iso2: str) -> float | None:
    if iso2 != "US":
        return None
    debt = ctx.store.latest_value("treasury:total_public_debt")
    gdp_points = [(day, value) for day, value in ctx.store.observations("worldbank:NY.GDP.MKTP.CD", "US")]
    if debt is None or not gdp_points:
        return None
    return debt_to_gdp_resilience(debt, gdp_points[-1][1])


def _level(score: float | None) -> str:
    if score is None:
        return "unscored"
    if score < 40:
        return "fragile"
    if score < 60:
        return "mixed"
    if score < 80:
        return "resilient"
    return "robust"

