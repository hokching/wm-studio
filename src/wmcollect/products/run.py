"""Run the 88 local analogues. This is separate from ``wmcollect run``."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from wmcollect.products.ai import AIClient, load_settings
from wmcollect.products.context import Context
from wmcollect.products.derive import derive
from wmcollect.products.fred import pull_fred
from wmcollect.products.registry import HANDLERS, dispatch
from wmcollect.products.report import write_analogue_report
from wmcollect.products.result import ProductResult
from wmcollect.products.snapshots import ingest, load_snapshots
from wmcollect.products.status import NOT_FINISHED, PHRASES
from wmcollect.products.store import Store

# Writes that later reads should see happen first.
_PRIORITY = {
    "RunScenario": 10,
    "TriggerSimulation": 10,
    "GetScenarioStatus": 30,
    "GetSimulationPackage": 30,
    "GetSimulationOutcome": 30,
    "GetForecastScorecard": 40,
    "GetForecasts": 40,
}


def run_products(
    *,
    snapshot_dir: str | Path = "coverage/snapshots",
    warehouse_path: str | Path = "data/products.sqlite",
    out_dir: str | Path = "coverage/products",
    report_path: str | Path = "coverage/ANALOGUES.md",
    ai_config: str | Path | None = "config/ai.example.json",
    env: dict | None = None,
    overrides: dict | None = None,
    only: list[str] | None = None,
    now: str | None = None,
    pull_keyed_fred: bool = True,
) -> list[ProductResult]:
    moment = now or datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    snapshots = load_snapshots(snapshot_dir)
    store = Store(warehouse_path)
    try:
        summary = ingest(store, snapshots, now=moment)
        if pull_keyed_fred:
            pull_fred(store, env)
        settings = load_settings(ai_config, env, overrides)
        context = Context(store=store, snapshots=snapshots, ai=AIClient(settings, env), now=moment, ingested=summary)
        derive(context)
        names = list(only) if only else sorted(HANDLERS, key=lambda name: (_PRIORITY.get(name, 50), name))
        results = []
        for name in names:
            request = {} if only else _default_request(name, context)
            try:
                results.append(dispatch(name, context, request))
            except Exception as exc:  # noqa: BLE001 - one analogue must not drop the other 87
                results.append(
                    ProductResult(
                        operation_id=name,
                        status=NOT_FINISHED,
                        method="The handler raised.",
                        body={"error": f"{type(exc).__name__}: {exc}"},
                        limitation=str(exc),
                        headline="handler raised",
                    )
                )
        write_outputs(results, out_dir, report_path, moment)
        return results
    finally:
        store.close()


def write_outputs(results: list[ProductResult], out_dir: str | Path, report_path: str | Path, generated_at: str) -> None:
    root = Path(out_dir)
    root.mkdir(parents=True, exist_ok=True)
    for result in results:
        (root / f"{result.operation_id}.json").write_text(
            json.dumps(result.envelope(generated_at), indent=2),
            encoding="utf-8",
        )
    Path(report_path).parent.mkdir(parents=True, exist_ok=True)
    Path(report_path).write_text(write_analogue_report(results, generated_at), encoding="utf-8")


def _default_request(operation_id: str, ctx: Context) -> dict:
    headline = ctx.ingested.sample_headline
    defaults = {
        "ExecuteBatch": {
            "operations": [
                {"operationId": "GetWingbitsStatus"},
                {"operationId": "GetEconomicStress"},
                {"operationId": "ListMonitoredCompanies"},
                {"operationId": "GetGivingSummary"},
                {"operationId": "ListXFeed"},
            ]
        },
        "ClassifyEvent": {"title": headline, "country": "VN"},
        "DeductSituation": {"query": headline or "What changed in the stored headlines?", "geoContext": "VN"},
        "SummarizeArticle": {"headlines": [headline] if headline else [], "bodies": [], "lang": "en", "mode": "brief"},
        "ListMarketImplications": {"frameworkId": "local"},
        "GetCountryIntelBrief": {"country_code": "VN"},
        "GetRegionalBrief": {"region_id": "east-asia"},
        "GetRegionalSnapshot": {"region_id": "east-asia"},
        "SearchIntelHistory": {"query": headline or "earthquake", "limit": 5},
        "GetSimilarEvents": {"situation": headline or "earthquake", "limit": 5},
        "GetCountryCoverage": {"country_code": "VN"},
        "GetCountryHistory": {"country": "US"},
        "GetCountrySignalObservations": {"country_code": "VN", "family": "news"},
        "GetRegimeHistory": {"region_id": "east-asia"},
        "GetIntelTimeline": {"limit": 20},
        "AnalyzeStock": {"symbol": "AAPL", "name": "Apple"},
        "BacktestStock": {"symbol": "AAPL", "eval_window_days": 5},
        "GetMarketBreadthHistory": {},
        "GetFearGreedIndex": {},
        "GetPhysicalDivergenceIndex": {"metals": ["gold"]},
        "GetEconomicStress": {},
        "GetMacroSignals": {},
        "GetChinaActivityNowcast": {},
        "GetCountryChokepointIndex": {"iso2": "JP", "hs2": "27"},
        "GetChokepointDependencies": {"chokepointId": "hormuz"},
        "GetCountryVulnerabilities": {"iso2": "JP"},
        "GetCountryCostShock": {"iso2": "JP", "chokepointId": "hormuz"},
        "GetMultiSectorCostShock": {"iso2": "JP", "chokepointId": "hormuz", "closureDays": 14},
        "GetBypassOptions": {"chokepointId": "hormuz", "cargoType": "crude", "closurePct": 50},
        "RouteIntelligence": {"fromIso2": "SA", "toIso2": "JP", "cargoType": "crude"},
        "GetRouteExplorerLane": {"fromIso2": "SA", "toIso2": "JP", "hs2": "27", "cargoType": "crude"},
        "ComputeEnergyShockScenario": {"country_code": "JP", "chokepoint_id": "hormuz", "disruption_pct": 50},
        "ListVulnerabilityRankings": {"pageSize": 10},
        "GetTemporalBaseline": {"type": "gps_bad_aircraft"},
        "GetResilienceScore": {"countryCode": "US"},
        "GetResilienceIndicators": {"countryCode": "US"},
        "GetFiveFactorScorecard": {"countryCode": "US"},
        "GetBlocScorecard": {"preset": "east-asia-sample"},
        "RunScenario": {"scenarioId": "local-hormuz-closure", "iso2": "JP"},
        "GetTheaterPosture": {"theater": "unspecified"},
        "GetCountryImageryEvidence": {"country_code": "US"},
        "GetConsumerPriceFreshness": {"market_code": "FAO"},
        "GetBootstrapData": {"tier": "fast"},
    }
    return defaults.get(operation_id, {})


def status_counts(results: list[ProductResult]) -> dict[str, int]:
    counts = {phrase: 0 for phrase in PHRASES.values()}
    for result in results:
        phrase = result.phrase()
        counts[phrase] = counts.get(phrase, 0) + 1
    return counts
