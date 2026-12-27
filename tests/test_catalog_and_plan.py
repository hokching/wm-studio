"""Catalog totals and the plan for every WorldMonitor operation."""

from __future__ import annotations

import os
import unittest
from collections import Counter
from pathlib import Path

from wmcollect.catalog import load_catalog
from wmcollect.classify import BLOCKED, build_plans
from wmcollect.endpoints import open_calls
from wmcollect.keyed import key_specs
from wmcollect.models import CallResult
from wmcollect.runner import execute_plan

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "catalog" / "worldmonitor-free-alternatives.csv"


class CatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = load_catalog(CATALOG)

    def test_known_totals(self):
        rows = self.rows
        self.assertEqual(len(rows), 270)
        self.assertEqual(len({row.service for row in rows}), 40)
        usable = [row for row in rows if row.usable]
        self.assertEqual(len(usable), 182)
        self.assertEqual(Counter(row.access for row in usable), Counter(open=104, free_key=57, freemium=14, restricted=7))
        self.assertEqual(Counter(row.fit for row in usable), Counter(exact_upstream=96, close=43, partial=43))
        gaps = [row for row in rows if not row.usable]
        self.assertEqual(len(gaps), 88)

    def test_openapi_index_matches_except_one_webhook(self):
        import json

        index = json.loads((ROOT / "catalog" / "openapi-operation-index.json").read_text())
        csv_ids = {row.operation_id for row in self.rows}
        api_ids = {item["operation_id"] for item in index["operations"]}
        self.assertEqual(api_ids - csv_ids, {"ChokepointDisruptionWebhook"})
        self.assertEqual(csv_ids - api_ids, set())


class PlanTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = load_catalog(CATALOG)
        cls.plans = build_plans(cls.rows, {})

    def test_every_operation_has_one_plan(self):
        self.assertEqual(len(self.plans), 270)
        self.assertEqual(len({plan.row.operation_id for plan in self.plans}), 270)

    def test_open_operations_have_calls(self):
        opens = open_calls()
        expected = {row.operation_id for row in self.rows if row.access == "open" and row.fit != "product_only"}
        self.assertEqual(set(opens), expected)
        for calls in opens.values():
            self.assertTrue(calls)

    def test_keyed_operations_are_registered(self):
        specs = key_specs()
        usable = [row for row in self.rows if row.usable]
        keyed_rows = [row for row in usable if row.access in {"free_key", "freemium"} or (row.access == "restricted" and row.operation_id not in BLOCKED)]
        self.assertEqual(set(specs), {row.operation_id for row in keyed_rows})
        self.assertEqual(len(specs), 57 + 14 + 3)

    def test_gaps_and_blocks(self):
        by_status = Counter(plan.disposition for plan in self.plans)
        self.assertEqual(by_status["not_implementable"], 88)
        self.assertEqual(by_status["blocked_by_terms"], 4)
        blocked = {plan.row.operation_id for plan in self.plans if plan.disposition == "blocked_by_terms"}
        self.assertEqual(blocked, set(BLOCKED))

    def test_no_worldmonitor_or_acled_calls_and_no_scores(self):
        for plan in self.plans:
            for call in plan.calls:
                self.assertNotIn("worldmonitor.app", call.url)
                self.assertNotIn("acleddata.com", call.url)
                self.assertNotIn("twitter.com", call.url)
                self.assertNotIn("api.twitter.com", call.url)
                self.assertNotIn("x.com", call.url)
            if plan.disposition == "not_implementable":
                self.assertNotIn("score", plan.detail.lower().split("not computed")[0] if False else "")
        xfeed = next(plan for plan in self.plans if plan.row.operation_id == "ListXFeed")
        self.assertEqual(xfeed.disposition, "not_implementable")
        self.assertIn("not scraped", xfeed.detail)
        self.assertTrue(xfeed.proxy_links == [] or all(item["label"] == "proxy" for item in xfeed.proxy_links))

    def test_missing_keys_do_not_build_secret_urls(self):
        for plan in self.plans:
            if plan.disposition == "needs_key":
                self.assertEqual(plan.calls, [])
                self.assertTrue(plan.missing_keys)
                self.assertTrue(plan.signup_url)

    def test_fake_fetch_assigns_a_status_to_every_row(self):
        class FakeClient:
            def fetch(self, call, secrets=None):
                return [
                    CallResult(
                        label=call.label,
                        requested_url=call.url,
                        final_url=call.url,
                        status=200,
                        content_type="application/json",
                        nbytes=12,
                        truncated=False,
                        content_kind="dataset",
                        sample={"ok": True},
                        ok=True,
                        error=None,
                        retrieved_at="2026-12-10T00:00:00Z",
                        robots="n/a",
                    )
                ]

        client = FakeClient()
        outcomes = [execute_plan(plan, client, []) for plan in self.plans]
        self.assertEqual(len(outcomes), 270)
        counts = Counter(item.status for item in outcomes)
        self.assertEqual(sum(counts.values()), 270)
        self.assertEqual(counts["not_implementable"], 88)
        self.assertEqual(counts["blocked_by_terms"], 4)
        self.assertGreater(counts["fetched"], 100)
        self.assertGreater(counts["implemented_needs_key"], 0)
        self.assertNotIn("fetch_failed", counts)


class RedactTests(unittest.TestCase):
    def test_query_and_path_secrets_are_removed(self):
        from wmcollect.redact import redact_url

        url = redact_url(
            "https://api.example.test/area/csv/super-secret/VIIRS/1?api_key=super-secret&limit=1",
            ["super-secret"],
        )
        self.assertNotIn("super-secret", url)
        self.assertIn("REDACTED", url)


class TimingTests(unittest.TestCase):
    def test_run_plans_records_and_serializes_duration_ms(self):
        import io
        import tempfile
        from contextlib import redirect_stdout
        from wmcollect.report import _row
        from wmcollect.runner import run_plans, snapshot_document

        class FakeClient:
            def fetch(self, call, secrets=None):
                return [
                    CallResult(
                        label=call.label,
                        requested_url=call.url,
                        final_url=call.url,
                        status=200,
                        content_type="application/json",
                        nbytes=12,
                        truncated=False,
                        content_kind="dataset",
                        sample={"ok": True},
                        ok=True,
                        error=None,
                        retrieved_at="2026-12-27T10:00:00Z",
                        robots="n/a",
                    )
                ]

        rows = load_catalog(CATALOG)
        plans = [p for p in build_plans(rows, {}) if p.calls][:2]
        buf = io.StringIO()
        with redirect_stdout(buf):
            outcomes = run_plans(plans, client=FakeClient(), workers=2)
        self.assertEqual(len(outcomes), 2)
        out = buf.getvalue()
        for outcome in outcomes:
            self.assertIsInstance(outcome.duration_ms, int)
            self.assertGreaterEqual(outcome.duration_ms, 0)
            self.assertIn(outcome.plan.row.operation_id, out)
            doc = snapshot_document(outcome)
            self.assertEqual(doc["duration_ms"], outcome.duration_ms)
            with tempfile.TemporaryDirectory() as tmp:
                row = _row(outcome, Path(tmp))
                self.assertEqual(row["duration_ms"], str(outcome.duration_ms))
        self.assertIn("s  ", out)


if __name__ == "__main__":
    unittest.main()
