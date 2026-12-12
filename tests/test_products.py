"""Local analogues and the configurable AI layer. No network and no API key."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from wmcollect.catalog import load_catalog
from wmcollect.classify import build_plans
from wmcollect.products.ai import AIClient, load_settings
from wmcollect.products.context import Context
from wmcollect.products.formulas import composite_stress, stress_score
from wmcollect.products.registry import HANDLERS, dispatch
from wmcollect.products.run import run_products
from wmcollect.products.snapshots import ingest, load_snapshots
from wmcollect.products.status import PHRASES
from wmcollect.products.store import Store
from wmcollect.runner import execute_plan
from wmcollect.models import CallResult

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "catalog" / "worldmonitor-free-alternatives.csv"


class RegistryTests(unittest.TestCase):
    def test_handlers_match_the_88_catalog_gaps(self):
        rows = load_catalog(CATALOG)
        gaps = {row.operation_id for row in rows if not row.usable}
        self.assertEqual(len(gaps), 88)
        self.assertEqual(set(HANDLERS), gaps)

    def test_fetch_modules_do_not_import_the_products_package(self):
        for name in ("runner.py", "classify.py", "endpoints.py", "keyed.py", "httpclient.py"):
            text = (ROOT / "src" / "wmcollect" / name).read_text(encoding="utf-8")
            self.assertNotIn("wmcollect.products", text)


class AIConfigTests(unittest.TestCase):
    def test_file_env_and_cli_override_in_that_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ai.json"
            path.write_text(
                json.dumps(
                    {
                        "provider": "openai-compatible",
                        "model": "file-model",
                        "embedding_provider": "openai-compatible",
                        "embedding_model": "file-embed",
                        "base_url": "https://example.test/v1",
                        "api_key_env": "FILE_KEY",
                    }
                ),
                encoding="utf-8",
            )
            from_file = load_settings(path, {})
            self.assertEqual(from_file.model, "file-model")
            from_env = load_settings(path, {"WM_AI_MODEL": "env-model", "WM_AI_PROVIDER": "gemini"})
            self.assertEqual(from_env.provider, "gemini")
            self.assertEqual(from_env.model, "env-model")
            self.assertEqual(from_env.base_url, "https://example.test/v1")
            from_cli = load_settings(path, {"WM_AI_MODEL": "env-model"}, {"model": "cli-model"})
            self.assertEqual(from_cli.model, "cli-model")

    def test_openrouter_alias_and_empty_key_is_not_ready(self):
        settings = load_settings(
            None,
            {},
            {
                "provider": "openrouter",
                "model": "any-model",
                "base_url": "https://openrouter.ai/api/v1",
                "api_key_env": "OPENROUTER_API_KEY",
            },
        )
        client = AIClient(settings, {})
        self.assertEqual(settings.provider, "openai-compatible")
        self.assertIn("OPENROUTER_API_KEY", client.chat_gap())
        self.assertFalse(client.chat_ready())

    def test_fake_provider_does_not_need_a_key_and_records_the_model(self):
        settings = load_settings(
            None,
            {},
            {"provider": "fake", "model": "fake-chat", "embedding_provider": "fake", "embedding_model": "fake-embed"},
        )
        client = AIClient(settings, {})
        self.assertEqual(client.chat_gap(), "")
        completed = client.complete_json(task="classify", system="classify", user="headline")
        self.assertEqual(completed.provider, "fake")
        self.assertEqual(completed.model, "fake-chat")
        self.assertIn("fake-provider", completed.text)
        vectors, provider, model = client.embed(["earthquake in japan", "earthquake in japan"])
        self.assertEqual((provider, model), ("fake", "fake-embed"))
        self.assertEqual(len(vectors[0]), 32)
        from wmcollect.products.formulas import cosine

        self.assertAlmostEqual(cosine(vectors[0], vectors[1]), 1.0, places=4)

    def test_unconfigured_classify_does_not_invent_a_category(self):
        result = _run_one("ClassifyEvent", {"title": "Port reopens after storm"}, ai={})
        self.assertEqual(result.status, "needs_ai_config")
        self.assertIsNone(result.body["classification"])
        self.assertNotIn("military", json.dumps(result.body))


class FormulaTests(unittest.TestCase):
    def test_vix_map_and_renormalized_composite(self):
        self.assertEqual(stress_score("VIXCLS", 12), 0)
        self.assertEqual(stress_score("VIXCLS", 40), 100)
        score, label = composite_stress([("VIXCLS", 26)])
        self.assertEqual(score, 50)
        self.assertEqual(label, "moderate")

    def test_stress_needs_data_until_observations_exist(self):
        missing = _run_one("GetEconomicStress", {})
        self.assertEqual(missing.status, "needs_data_key")
        self.assertIsNone(missing.body["compositeScore"])
        self.assertTrue(all(item["missing"] for item in missing.body["components"]))
        with _warehouse() as (store, ctx):
            store.add_observation("VIXCLS", "2026-12-01", 26, "fixture")
            store.add_observation("STLFSI4", "2026-12-01", 0, "fixture")
            store.commit()
            found = dispatch("GetEconomicStress", ctx, {})
        self.assertEqual(found.status, "implemented")
        self.assertEqual(found.body["compositeScore"], 50)
        self.assertFalse(found.body["unavailable"])

    def test_breadth_is_not_the_sp500_and_uses_stored_closes(self):
        empty = _run_one("GetMarketBreadthHistory", {})
        self.assertEqual(empty.status, "implemented_as_proxy")
        self.assertTrue(empty.body["unavailable"])
        self.assertIn("S&P 500", empty.method)
        with _warehouse() as (store, ctx):
            for index in range(25):
                store.add_price("AAA", f"2026-01-{index+1:02d}" if index < 31 else "2026-02-01", 10 + index)
                store.add_price("BBB", f"2026-01-{index+1:02d}" if index < 31 else "2026-02-01", 50 - index)
            store.commit()
            found = dispatch("GetMarketBreadthHistory", ctx, {})
        self.assertFalse(found.body["unavailable"])
        self.assertEqual(found.body["symbolCount"], 2)
        self.assertEqual(found.body["currentPctAbove20d"], 50)
        self.assertNotIn("GSPC", json.dumps(found.body))

    def test_fear_greed_does_not_copy_cnn(self):
        result = _run_one("GetFearGreedIndex", {})
        self.assertIsNone(result.body["cnnFearGreed"])
        self.assertIsNone(result.body["cnnLabel"])
        self.assertTrue(result.body["breadth"]["degraded"])

    def test_energy_shock_uses_the_published_constant(self):
        result = _run_one("ComputeEnergyShockScenario", {"country_code": "JP", "chokepoint_id": "hormuz", "disruption_pct": 50})
        self.assertEqual(result.body["crudeLossKbd"], 8000)
        self.assertFalse(result.body["gasImpact"]["dataAvailable"])
        self.assertIsNone(result.body["gasImpact"].get("lngDisruptionTj"))

    def test_backtest_and_history_round_trip(self):
        with _warehouse() as (store, ctx):
            price = 100
            for index in range(80):
                price = price * (1.01 if index % 5 else 0.97)
                store.add_price("ZZ", f"2026-{(index // 28) + 1:02d}-{(index % 28) + 1:02d}", price)
            store.commit()
            analysis = dispatch("AnalyzeStock", ctx, {"symbol": "ZZ"})
            self.assertEqual(analysis.status, "needs_ai_config")
            self.assertTrue(analysis.body["available"])
            self.assertIsNone(analysis.body["summary"])
            replay = dispatch("BacktestStock", ctx, {"symbol": "ZZ", "eval_window_days": 5})
            self.assertEqual(replay.status, "implemented")
            self.assertGreater(replay.body["evaluationsRun"], 0)
            stored = dispatch("ListStoredStockBacktests", ctx, {"symbols": ["ZZ"]})
            self.assertEqual(len(stored.body["items"]), 1)

    def test_five_factor_emits_nothing_without_pillar_series(self):
        result = _run_one("GetFiveFactorScorecard", {"countryCode": "US"})
        self.assertTrue(result.body["unavailable"])
        self.assertTrue(all(pillar["score"] is None for pillar in result.body["scorecard"]["pillars"]))
        with _warehouse() as (store, ctx):
            store.add_observation("pillar:food", "2026", 82, "fixture", entity="US")
            store.commit()
            found = dispatch("GetFiveFactorScorecard", ctx, {"countryCode": "US"})
        self.assertFalse(found.body["unavailable"])
        food = next(item for item in found.body["scorecard"]["pillars"] if item["factor"] == "food")
        self.assertEqual(food["score"], 5)
        energy = next(item for item in found.body["scorecard"]["pillars"] if item["factor"] == "energy")
        self.assertIsNone(energy["score"])


class StoreTests(unittest.TestCase):
    def test_company_watchlist_and_batch(self):
        with _warehouse() as (store, ctx):
            created = dispatch("CreateMonitoredCompany", ctx, {"name": "Example Mills", "ticker": "EXM"})
            company_id = created.body["company"]["id"]
            listed = dispatch("ListMonitoredCompanies", ctx, {})
            self.assertEqual(listed.body["companies"][0]["ticker"], "EXM")
            paused = dispatch("SetMonitoredCompanyState", ctx, {"companyId": company_id, "lifecycle": "paused"})
            self.assertEqual(paused.body["company"]["lifecycle"], "paused")
            batch = dispatch(
                "ExecuteBatch",
                ctx,
                {"operations": [{"operationId": "GetCompanyMonitoringStatus"}, {"operationId": "ExecuteBatch"}]},
            )
            self.assertEqual(batch.body["succeeded"], 1)
            self.assertEqual(batch.body["failed"], 1)
            self.assertEqual(store.companies("paused")[0]["name"], "Example Mills")

    def test_summary_cache_keeps_provider_and_model(self):
        with _warehouse() as (store, ctx):
            ctx.ai = AIClient(
                load_settings(None, {}, {"provider": "fake", "model": "fake-chat", "embedding_provider": "fake", "embedding_model": "fake-embed"}),
                {},
            )
            written = dispatch("SummarizeArticle", ctx, {"headlines": ["Storm closes a port"], "bodies": ["The port closed."]})
            self.assertEqual(written.status, "implemented")
            self.assertEqual(written.provider, "fake")
            self.assertEqual(written.model, "fake-chat")
            self.assertIn("fake-provider", written.body["summary"])
            from wmcollect.products.ops_intel import _summary_key

            cached = dispatch("GetSummarizeArticleCache", ctx, {"cache_key": _summary_key({"headlines": ["Storm closes a port"], "bodies": ["The port closed."]})})
            self.assertEqual(cached.body["provider"], "fake")
            self.assertEqual(cached.body["summary"], written.body["summary"])

    def test_embeddings_rank_a_related_event_first(self):
        with _warehouse() as (store, ctx):
            ctx.ai = AIClient(
                load_settings(None, {}, {"provider": "fake", "model": "fake-chat", "embedding_provider": "fake", "embedding_model": "fake-embed"}),
                {},
            )
            store.add_event(domain="disaster", title="earthquake in japan", country="JP", occurred_at="2026-12-01")
            store.add_event(domain="economic", title="dairy prices", country="NZ", occurred_at="2026-12-02")
            store.commit()
            found = dispatch("GetSimilarEvents", ctx, {"situation": "earthquake in japan", "limit": 2})
            self.assertEqual(found.status, "implemented")
            self.assertEqual(found.provider, "fake")
            self.assertEqual(found.model, "fake-embed")
            self.assertEqual(found.body["records"][0]["title"], "earthquake in japan")
            self.assertAlmostEqual(found.body["records"][0]["score"], 1.0, places=4)
            self.assertLess(found.body["records"][1]["score"], 1.0)

    def test_webhook_registration_does_not_call_the_network(self):
        with _warehouse() as (store, ctx):
            with patch("urllib.request.urlopen", side_effect=AssertionError("network")):
                created = dispatch("RegisterWebhook", ctx, {"callbackUrl": "https://example.test/hook", "eventType": "chokepoint"})
            self.assertTrue(created.body["secret"])
            listed = dispatch("ListWebhooks", ctx, {})
            self.assertNotIn("secret", json.dumps(listed.body))
            self.assertEqual(listed.body["webhooks"][0]["subscriberId"], created.body["subscriberId"])

    def test_refuses_x_turnstile_and_client_baselines(self):
        self.assertEqual(_run_one("ListXFeed", {}).status, "not_meaningfully_implementable")
        self.assertEqual(_run_one("ListXFeed", {}).body["posts"], [])
        self.assertEqual(_run_one("RegisterInterest", {"email": "person@example.test", "turnstileToken": "x"}).status, "not_meaningfully_implementable")
        self.assertEqual(_run_one("RecordBaselineSnapshot", {"type": "news", "count": 99}).body["updated"], False)

    def test_live_stress_increases_the_exposure_index(self):
        calm = _run_one("GetCountryChokepointIndex", {"iso2": "JP"})
        with _warehouse() as (store, ctx):
            store.add_observation("chokepoint:hormuz:tankers", "2026-12-01", 100, "fixture", entity="hormuz")
            store.add_observation("chokepoint:hormuz:tankers", "2026-12-02", 40, "fixture", entity="hormuz")
            store.commit()
            stressed = dispatch("GetCountryChokepointIndex", ctx, {"iso2": "JP"})
        self.assertGreater(stressed.body["vulnerabilityIndex"], calm.body["vulnerabilityIndex"])


class SnapshotRunTests(unittest.TestCase):
    def test_products_command_covers_stored_snapshots_without_network(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch("urllib.request.urlopen", side_effect=AssertionError("network")):
                results = run_products(
                    snapshot_dir=ROOT / "coverage" / "snapshots",
                    warehouse_path=Path(tmp) / "warehouse.sqlite",
                    out_dir=Path(tmp) / "out",
                    report_path=Path(tmp) / "ANALOGUES.md",
                    ai_config=ROOT / "config" / "ai.example.json",
                    env={},
                    pull_keyed_fred=False,
                )
            self.assertEqual(len(results), 88)
            self.assertEqual({item.status for item in results} - set(PHRASES), set())
            self.assertNotIn("not_finished", {item.status for item in results})
            by_id = {item.operation_id: item for item in results}
            self.assertEqual(by_id["GetEconomicStress"].status, "needs_data_key")
            self.assertEqual(by_id["ClassifyEvent"].status, "needs_ai_config")
            self.assertIsNone(by_id["ClassifyEvent"].body["classification"])
            self.assertEqual(by_id["ComputeEnergyShockScenario"].body["crudeLossKbd"], 8000)
            self.assertGreater(by_id["GetCountryChokepointIndex"].body["vulnerabilityIndex"], 0)
            self.assertEqual(by_id["GetWingbitsStatus"].body["configured"], False)
            self.assertFalse(by_id["GetGivingSummary"].body["dataAvailable"])
            corridors = json.loads(by_id["GetChinaCorridorControlTowers"].body["payloadJson"])
            suez = next(item for item in corridors["corridors"] if item["id"] == "suez")
            hormuz = next(item for item in corridors["corridors"] if item["id"] == "hormuz")
            self.assertEqual(suez["latestTankerCount"], 17)
            self.assertIsNone(hormuz["latestTankerCount"])
            self.assertIsNone(by_id["GetTemporalBaseline"].body["z"])
            self.assertEqual(by_id["GetTemporalBaseline"].body["current"], 714)
            self.assertEqual(by_id["GetTemporalBaseline"].body["sampleCount"], 5)
            self.assertTrue(by_id["GetFiveFactorScorecard"].body["unavailable"])
            self.assertEqual(by_id["GetForecasts"].body["forecasts"], [])
            self.assertEqual(by_id["GetCompanyMonitoringStatus"].body["companyCount"], 0)
            self.assertEqual(by_id["CreateMonitoredCompany"].body["company"], None)
            self.assertEqual(by_id["ListEnergyDisruptions"].body["events"], [])
            self.assertIn("suez 1 day", by_id["ListEnergyDisruptions"].headline)
            self.assertIn("panama 1 day", by_id["ListEnergyDisruptions"].headline)
            text = (Path(tmp) / "ANALOGUES.md").read_text(encoding="utf-8")
            self.assertIn("wmcollect.products", text)
            self.assertIn("python3 -m wmcollect products", text)

    def test_explicit_writes_read_stored_filings_without_touching_the_lasting_warehouse(self):
        lasting = ROOT / "data" / "products.sqlite"
        before = lasting.stat().st_mtime_ns if lasting.exists() else None
        snapshots = load_snapshots(ROOT / "coverage" / "snapshots")
        with _warehouse() as (store, ctx):
            ctx.snapshots = snapshots
            created = dispatch("CreateMonitoredCompany", ctx, {"name": "PACCAR INC", "ticker": "PCAR"})
            company_id = created.body["company"]["id"]
            self.assertEqual(created.body["company"]["coverage"], "partial")
            coverage = dispatch("GetCompanyCoverage", ctx, {"companyId": company_id})
            self.assertEqual(coverage.body["coverage"]["sources"], ["ListMaterialEvents"])
            impacts = dispatch("ListCompanyEventImpacts", ctx, {"companyId": company_id})
            self.assertEqual(len(impacts.body["impacts"]), 1)
            event = dispatch("GetCompanyMaterialEvent", ctx, {"impactId": impacts.body["impacts"][0]["id"]})
            evidence = event.body["evidence"][0]
            self.assertEqual(evidence["accession"], "0001193125-26-492836")
            self.assertIn("Item 5.02", evidence["items"])
            self.assertEqual(evidence["source"], "ListMaterialEvents")
            self.assertIsNone(event.body["impact"]["confidence"])
            missed = dispatch("CreateMonitoredCompany", ctx, {"name": "IN", "ticker": "IN"})
            self.assertEqual(missed.body["company"]["coverage"], "none")
            renamed = dispatch(
                "UpdateMonitoredCompany",
                ctx,
                {"companyId": missed.body["company"]["id"], "name": "CASTLE BIOSCIENCES INC"},
            )
            self.assertEqual(renamed.body["company"]["coverage"], "partial")
            imported = dispatch(
                "ImportMonitoredCompanyBatch",
                ctx,
                {"companies": [{"name": "Federal Home Loan Bank of Atlanta"}, {"ticker": "NOPE"}]},
            )
            self.assertEqual(imported.body["createdCount"], 1)
            self.assertEqual(imported.body["rejectedCount"], 1)
            state = dispatch("SetMonitoredCompanyState", ctx, {"companyId": company_id, "lifecycle": "paused"})
            self.assertEqual(state.body["company"]["lifecycle"], "paused")
            report = dispatch("SubmitReport", ctx, {"message": "isolated note"})
            self.assertTrue(report.body["reportId"].startswith("rpt_"))
            error = dispatch("SubmitErrorReport", ctx, {"message": "isolated correction"})
            reviewed = dispatch("ReviewErrorReport", ctx, {"reportId": error.body["reportId"], "decision": "reject"})
            self.assertEqual(reviewed.body["report"]["status"], "rejected")
            with patch("urllib.request.urlopen", side_effect=AssertionError("network")):
                hook = dispatch("RegisterWebhook", ctx, {"callbackUrl": "https://example.test/hook", "eventType": "filing"})
            self.assertTrue(hook.body["secret"])
            self.assertEqual(len(store.companies()), 3)
        if before is None:
            self.assertFalse(lasting.exists())
        else:
            self.assertEqual(lasting.stat().st_mtime_ns, before)

    def test_fetch_plan_still_marks_the_88_not_implementable(self):
        plans = build_plans(load_catalog(CATALOG), {})

        class FakeClient:
            def fetch(self, call, secrets=None):
                return [
                    CallResult(
                        label=call.label,
                        requested_url=call.url,
                        final_url=call.url,
                        status=200,
                        content_type="application/json",
                        nbytes=2,
                        truncated=False,
                        content_kind="dataset",
                        sample={"ok": True},
                        ok=True,
                        error=None,
                        retrieved_at="2026-12-11T00:00:00Z",
                        robots="n/a",
                    )
                ]

        outcomes = [execute_plan(plan, FakeClient(), []) for plan in plans]
        gaps = [item for item in outcomes if item.plan.row.operation_id in HANDLERS]
        self.assertEqual({item.status for item in gaps}, {"not_implementable"})
        self.assertTrue(all("worldmonitor.app" not in call.url for plan in plans for call in plan.calls))


class IngestTests(unittest.TestCase):
    def test_snapshots_load_and_ignore_ellipsis(self):
        snapshots = load_snapshots(ROOT / "coverage" / "snapshots")
        self.assertIn("GetChokepointStatus", snapshots)
        with tempfile.TemporaryDirectory() as tmp:
            store = Store(Path(tmp) / "w.sqlite")
            summary = ingest(store, snapshots, now="2026-12-12T00:00:00Z")
            self.assertGreater(summary.article_count, 0)
            self.assertIsNotNone(store.latest_value("treasury:total_public_debt"))
            self.assertTrue(store.observations("chokepoint:suez:tankers", "suez"))
            gps_days = [day for day, _ in store.observations("gps:bad_aircraft")]
            self.assertEqual(gps_days, ["2026-12-04", "2026-12-05", "2026-12-06", "2026-12-07", "2026-12-08", "2026-12-09"])
            store.close()

    def test_complete_gps_lines_are_read_and_a_split_preview_keeps_only_the_tail(self):
        complete = _snapshot(
            "ListGpsInterference",
            {
                "lines": [
                    "date,suspect,num_bad_aircraft_hexes,source",
                    "2026-12-01,false,10,merged",
                    "2026-12-02,false,20,merged",
                ],
                "line_count_in_sample": 3,
                "complete": True,
            },
        )
        split = _snapshot(
            "ListGpsInterference",
            {
                "lines": ["date,suspect,num_bad_aircraft_hexes,source", "2022-02-14,true,89,adsbexchange"],
                "tail": ["2026-12-09,false,714,merged"],
                "line_count_in_sample": 1759,
            },
        )
        with tempfile.TemporaryDirectory() as tmp:
            store = Store(Path(tmp) / "w.sqlite")
            ingest(store, {"ListGpsInterference": complete}, now="2026-12-12T00:00:00Z")
            self.assertEqual(
                store.observations("gps:bad_aircraft"),
                [("2026-12-01", 10.0), ("2026-12-02", 20.0)],
            )
            store.close()
        with tempfile.TemporaryDirectory() as tmp:
            store = Store(Path(tmp) / "w.sqlite")
            ingest(store, {"ListGpsInterference": split}, now="2026-12-12T00:00:00Z")
            self.assertEqual(store.observations("gps:bad_aircraft"), [("2026-12-09", 714.0)])
            store.close()

    def test_truncated_chokepoint_json_drops_the_unfinished_object(self):
        whole = json.dumps(
            {
                "features": [
                    {"attributes": {"portname": "Suez Canal", "date": "2026-12-06", "n_tanker": 17}},
                    {"attributes": {"portname": "Suez Canal", "date": "2026-12-05", "n_tanker": 16}},
                ]
            }
        )
        cut = whole[: whole.rfind('{"attributes"') + 20]
        self.assertRaises(json.JSONDecodeError, json.loads, cut)
        document = _snapshot("GetChokepointHistory", cut)
        with tempfile.TemporaryDirectory() as tmp:
            store = Store(Path(tmp) / "w.sqlite")
            summary = ingest(store, {"GetChokepointHistory": document}, now="2026-12-12T00:00:00Z")
            self.assertEqual(store.observations("chokepoint:suez:tankers", "suez"), [("2026-12-06", 17.0)])
            self.assertTrue(any("truncated JSON string" in note for note in summary.notes))
            store.close()

    def test_polymarket_list_reads_outcome_prices_and_does_not_invent_a_metaculus_probability(self):
        markets = _snapshot(
            "ListPredictionMarkets",
            [{"id": "99", "question": "Will it rain?", "outcomePrices": '["0.25", "0.75"]'}],
            label="polymarket_markets",
        )
        markets["calls"].append(
            {
                "label": "metaculus_questions",
                "ok": True,
                "sample": {
                    "results": [
                        {
                            "id": 7,
                            "title": "A stored question",
                            "question": {"title": "A stored question"},
                            "resolved": False,
                        }
                    ]
                },
            }
        )
        with tempfile.TemporaryDirectory() as tmp:
            store = Store(Path(tmp) / "w.sqlite")
            ingest(store, {"ListPredictionMarkets": markets}, now="2026-12-12T00:00:00Z")
            forecasts = list(store.forecasts())
            self.assertEqual(len(forecasts), 1)
            self.assertEqual(forecasts[0]["probability"], 0.25)
            self.assertEqual(forecasts[0]["resolved"], 0)
            self.assertIsNone(forecasts[0]["outcome"])
            titles = [row["title"] for row in store.list_events(domain="market", limit=10)]
            self.assertIn("Will it rain?", titles)
            self.assertIn("A stored question", titles)
            self.assertFalse(any(title.startswith("{") for title in titles))
            store.close()


def _snapshot(operation_id: str, sample, label: str = "sample") -> dict:
    return {
        "worldmonitor_operation_id": operation_id,
        "status": "fetched",
        "retrieved_at": "2026-12-12T00:00:00Z",
        "calls": [{"label": label, "ok": True, "sample": sample}],
    }


def _warehouse():
    return _Warehouse()


class _Warehouse:
    def __enter__(self):
        self.tmp = tempfile.TemporaryDirectory()
        store = Store(Path(self.tmp.name) / "w.sqlite")
        from wmcollect.products.snapshots import IngestSummary

        ctx = Context(
            store=store,
            snapshots={},
            ai=AIClient(load_settings(None, {}), {}),
            now="2026-12-12T00:00:00Z",
            ingested=IngestSummary(retrieved_on="2026-12-12"),
        )
        self.store = store
        return store, ctx

    def __exit__(self, exc_type, exc, tb):
        self.store.close()
        self.tmp.cleanup()
        return False


def _run_one(operation_id: str, request: dict, ai: dict | None = None):
    with _warehouse() as (store, ctx):
        if ai is not None:
            ctx.ai = AIClient(load_settings(None, {}, ai), {})
        return dispatch(operation_id, ctx, request)


if __name__ == "__main__":
    unittest.main()
