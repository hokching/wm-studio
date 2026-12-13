"""Snapshot studio: selection, windows, stored runs, and the existing collector."""

from __future__ import annotations

import json
import tarfile
import tempfile
import threading
import time
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from wmcollect.models import Outcome
from wmcollect.studio.archive import Studio, extract_json_archive
from wmcollect.studio.documents import document_index, read_document
from wmcollect.studio.markdown import render_markdown
from wmcollect.studio.server import bind_server
from wmcollect.studio.windows import assess_selection

ROOT = Path(__file__).resolve().parents[1]


class WindowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.studio = Studio(ROOT, work_dir=Path(tempfile.mkdtemp(prefix="studio-windows-")))

    def test_gdelt_burst_names_source_operations_and_window(self):
        warnings = self.studio.warnings_for(
            ["SearchGdeltDocuments", "ListNewsPool", "SearchHeadlines"],
            now=datetime(2026, 12, 13, tzinfo=timezone.utc),
        )
        gdelt = [item for item in warnings if item["host"] == "api.gdeltproject.org"]
        self.assertEqual(len(gdelt), 1)
        message = gdelt[0]["message"]
        self.assertIn("GDELT DOC 2.0", message)
        self.assertIn("five seconds", message)
        self.assertIn("SearchGdeltDocuments", message)
        self.assertIn("ListNewsPool", message)
        self.assertIn("SearchHeadlines", message)
        self.assertIn("not sent as a burst", message)

    def test_one_nominatim_call_does_not_warn(self):
        warnings = self.studio.warnings_for(["ReverseGeocode"], now=datetime(2026, 12, 13, tzinfo=timezone.utc))
        self.assertEqual(warnings, [])

    def test_two_nominatim_calls_warn(self):
        warnings = self.studio.warnings_for(["ReverseGeocode", "SearchPlace"])
        nominatim = [item for item in warnings if item["host"] == "nominatim.openstreetmap.org"]
        self.assertEqual(len(nominatim), 1)
        self.assertIn("one request per second", nominatim[0]["message"])
        self.assertEqual(nominatim[0]["operations"], ["ReverseGeocode", "SearchPlace"])

    def test_saved_window_still_open(self):
        now = datetime(2026, 12, 13, 8, 0, tzinfo=timezone.utc)
        warnings = assess_selection(
            self.studio.by_id,
            ["SearchGdeltDocuments"],
            now=now,
            last_seen={"api.gdeltproject.org": "2026-12-13T07:59:50Z"},
        )
        self.assertEqual(len(warnings), 1)
        self.assertIn("will wait", warnings[0]["message"])
        self.assertGreater(warnings[0]["remaining_seconds"], 0)

    def test_ecb_security_check_is_named(self):
        warnings = self.studio.warnings_for(["GetEcbFxRates", "GetEuYieldCurve"])
        ecb = [item for item in warnings if item["host"] == "data-api.ecb.europa.eu"]
        self.assertEqual(len(ecb), 1)
        self.assertIn("GetEcbFxRates", ecb[0]["message"])
        self.assertIn("GetEuYieldCurve", ecb[0]["message"])
        self.assertIn("Security Check", ecb[0]["message"])
        self.assertIn("user agent will not be changed", ecb[0]["message"])


class InventoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.studio = Studio(ROOT, work_dir=Path(tempfile.mkdtemp(prefix="studio-inventory-")), env={})

    def test_all_270_and_both_paths(self):
        inventory = self.studio.inventory()
        self.assertEqual(inventory["count"], 270)
        self.assertEqual(inventory["collector_count"], 182)
        self.assertEqual(inventory["products_count"], 88)
        self.assertFalse(inventory["worldmonitor_called"])
        self.assertIn("ChokepointDisruptionWebhook", inventory["openapi_ids_not_in_catalog"])
        paths = {item["operation_id"]: item["run_path"] for item in inventory["operations"]}
        self.assertEqual(paths["GetWingbitsStatus"], "products")
        self.assertEqual(paths["ListWorldBankIndicators"], "collector")
        wingbits = next(item for item in inventory["operations"] if item["operation_id"] == "GetWingbitsStatus")
        self.assertEqual(wingbits["products_status"], "implemented")
        self.assertIn("local handler ran", wingbits["status_note"])

    def test_reference_runs_keep_repository_snapshots(self):
        runs = {item["id"]: item for item in self.studio.list_runs()}
        self.assertIn("repo-collector-2026-12-10", runs)
        self.assertIn("repo-products-2026-12-12", runs)
        self.assertEqual(runs["repo-collector-2026-12-10"]["operation_count"], 117)
        self.assertEqual(runs["repo-products-2026-12-12"]["operation_count"], 88)
        self.assertIn("10 December 2026", runs["repo-collector-2026-12-10"]["note"])
        self.assertIn("retest-2026-12-12", runs)
        self.assertEqual(runs["retest-2026-12-12"]["operation_count"], 117)
        older = self.studio.operation("repo-collector-2026-12-10", "SearchGdeltDocuments")
        newer = self.studio.operation("retest-2026-12-12", "SearchGdeltDocuments")
        self.assertTrue(older["retrieved_at"].startswith("2026-12-10"))
        self.assertTrue(newer["retrieved_at"].startswith("2026-12-12"))
        self.assertNotEqual(older["retrieved_at"], newer["retrieved_at"])
        stored = self.studio.operation("repo-collector-2026-12-10", "SearchGdeltDocuments")
        self.assertEqual(stored["result_kind"], "collector")
        self.assertEqual(stored["status"], "fetched")
        self.assertTrue(stored["body"]["calls"])
        analogue = self.studio.operation("repo-products-2026-12-12", "GetWingbitsStatus")
        self.assertEqual(analogue["result_kind"], "products")
        self.assertEqual(analogue["status"], "implemented")
        self.assertFalse(analogue["body"]["worldmonitor_product"])
        self.assertIn("configured", analogue["body"]["result"])

    def test_reference_documents_are_readable(self):
        index = document_index(ROOT)
        self.assertNotIn("worldmonitor-openapi.yaml", index["missing"])
        self.assertNotIn("worldmonitor-ops-descriptions.txt", index["missing"])
        self.assertNotIn("ten-ops-explained.md", index["missing"])
        self.assertNotIn("eighteen-ops-explained.md", index["missing"])
        self.assertNotIn("remaining-ops-explained.md", index["missing"])
        self.assertNotIn("not-implemented-assessment.md", index["missing"])
        self.assertNotIn("worldmonitor-case-handoff.md", index["missing"])
        self.assertNotIn("api-key-requirements.md", index["missing"])
        self.assertNotIn("full-retest-20261212-snapshots.tar.gz", index["missing"])
        spec = read_document(ROOT, "worldmonitor-openapi-yaml")
        self.assertTrue(spec["text"].startswith("openapi: 3.1.0"))
        described = read_document(ROOT, "worldmonitor-ops-descriptions-txt")
        self.assertIn("ListAircraftEmergencies", described["text"])
        explained = read_document(ROOT, "ten-ops-explained-md")
        self.assertIn("What the 10 local results mean", explained["text"])
        self.assertIn("<h1>", explained["html"])
        actual = read_document(ROOT, "ten-ops-actual-results-md")
        self.assertIn("<redacted>", actual["text"])
        self.assertNotIn("whsec_", actual["text"])
        eighteen = read_document(ROOT, "eighteen-ops-explained-md")
        self.assertGreater(len(eighteen["text"]), 1000)
        remaining = read_document(ROOT, "remaining-ops-explained-md")
        self.assertGreater(len(remaining["text"]), 1000)
        archive = read_document(ROOT, "snapshot-archive")
        self.assertFalse(archive["missing"])
        self.assertIn("SearchGdeltDocuments.json", archive["text"])
        self.assertIn("10 December 2026", archive["note"])
        listing = read_document(ROOT, "operation-listing")
        self.assertIn("GetWingbitsStatus", listing["text"])


class FetchTests(unittest.TestCase):
    def setUp(self):
        self.work = Path(tempfile.mkdtemp(prefix="studio-fetch-"))
        self.studio = Studio(ROOT, work_dir=self.work, env={})
        self.coverage_bytes = (ROOT / "coverage" / "ANALOGUES.md").read_bytes()
        self.snapshot_bytes = (ROOT / "coverage" / "snapshots" / "SearchGdeltDocuments.json").read_bytes()
        self.product_bytes = (ROOT / "coverage" / "products" / "GetWingbitsStatus.json").read_bytes()

    def tearDown(self):
        self.assertEqual((ROOT / "coverage" / "ANALOGUES.md").read_bytes(), self.coverage_bytes)
        self.assertEqual((ROOT / "coverage" / "snapshots" / "SearchGdeltDocuments.json").read_bytes(), self.snapshot_bytes)
        self.assertEqual((ROOT / "coverage" / "products" / "GetWingbitsStatus.json").read_bytes(), self.product_bytes)

    def test_needs_key_and_blocked_use_the_collector_and_keep_both_runs(self):
        needs = next(plan.row.operation_id for plan in self.studio.plans if plan.disposition == "needs_key")
        first = self._wait(self.studio.start([needs, "ListAcledEvents"]))
        second = self._wait(self.studio.start(["ListAcledEvents"]))
        self.assertEqual(first["status"], "complete")
        key_row = self.studio.operation(first["id"], needs)
        blocked = self.studio.operation(first["id"], "ListAcledEvents")
        self.assertEqual(key_row["result_kind"], "collector")
        self.assertEqual(key_row["status"], "implemented_needs_key")
        self.assertTrue(key_row["missing_keys"])
        self.assertIn("Needs", key_row["detail"])
        self.assertEqual(blocked["status"], "blocked_by_terms")
        self.assertIn("ACLED", blocked["detail"])
        ids = [item["id"] for item in self.studio.list_runs()]
        self.assertIn(first["id"], ids)
        self.assertIn(second["id"], ids)
        self.assertIn("repo-collector-2026-12-10", ids)

    def test_collector_calls_run_concurrently(self):
        ids = [plan.row.operation_id for plan in self.studio.plans if plan.disposition == "needs_key"][:4]
        calls = []

        def fake(plan, client, secrets):
            calls.append(plan.row.operation_id)
            time.sleep(0.25)
            return Outcome(plan=plan, status="fetch_failed", error="stub", detail="stub", retrieved_at="2026-12-13T00:00:00Z")

        with patch("wmcollect.studio.archive.execute_plan", side_effect=fake):
            started = time.monotonic()
            manifest = self._wait(self.studio.start(ids))
            elapsed = time.monotonic() - started
        self.assertEqual(manifest["status"], "complete")
        self.assertEqual(sorted(calls), sorted(ids))
        self.assertLess(elapsed, 0.8, f"calls looked sequential: {elapsed:.2f}s")
        stored = self.studio.operation(manifest["id"], ids[0])
        self.assertEqual(stored["body"]["status"], "fetch_failed")
        self.assertEqual(stored["error"], "stub")

    def test_products_module_stores_the_local_body(self):
        manifest = self._wait(self.studio.start(["GetWingbitsStatus"]), timeout=90)
        self.assertEqual(manifest["status"], "complete", manifest.get("error"))
        record = self.studio.operation(manifest["id"], "GetWingbitsStatus")
        self.assertEqual(record["result_kind"], "products")
        self.assertEqual(record["status"], "implemented")
        self.assertIn("local handler ran", record["status_note"])
        self.assertFalse(record["body"]["worldmonitor_product"])
        self.assertIn("result", record["body"])
        self.assertTrue((self.work / "runs" / manifest["id"] / "products-report.md").is_file())

    def test_december_retest_stays_separate_from_coverage(self):
        self.assertEqual(self.studio.archive_status["imported_run"], "retest-2026-12-12")
        self.assertEqual(self.studio.archive_status["json_files"], 117)
        stored = self.studio.operation("retest-2026-12-12", "SearchGdeltDocuments")
        self.assertEqual(stored["result_kind"], "collector")
        self.assertTrue(stored["retrieved_at"].startswith("2026-12-12"))
        coverage = json.loads((ROOT / "coverage" / "snapshots" / "SearchGdeltDocuments.json").read_text())
        self.assertTrue(coverage["retrieved_at"].startswith("2026-12-10"))
        self.assertNotEqual(coverage["retrieved_at"], stored["retrieved_at"])

    def _wait(self, manifest: dict, timeout: float = 20) -> dict:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            current = self.studio.manifest(manifest["id"])
            if current.get("status") != "running":
                return current
            time.sleep(0.05)
        self.fail(f"run {manifest['id']} still running")


class ServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.work = Path(tempfile.mkdtemp(prefix="studio-http-"))
        cls.studio = Studio(ROOT, work_dir=cls.work, env={})
        cls.httpd = bind_server(cls.studio, "127.0.0.1", 0)
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()
        cls.port = cls.httpd.server_address[1]

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()

    def test_page_catalog_and_cross_site_post(self):
        page = self._request("GET", "/")
        self.assertEqual(page.status, 200)
        self.assertIn(b"Snapshot studio", page.read())
        catalog = json.loads(self._request("GET", "/api/operations").read())
        self.assertEqual(catalog["count"], 270)
        refused = self._request(
            "POST",
            "/api/runs",
            body={"operation_ids": ["ListAcledEvents"]},
            headers={"Sec-Fetch-Site": "cross-site"},
        )
        self.assertEqual(refused.status, 403)
        allowed = self._request(
            "POST",
            "/api/warnings",
            body={"operation_ids": ["SearchGdeltDocuments", "ListNewsPool"]},
            headers={"Sec-Fetch-Site": "same-origin"},
        )
        self.assertEqual(allowed.status, 200)
        warnings = json.loads(allowed.read())["warnings"]
        self.assertTrue(any(item["host"] == "api.gdeltproject.org" for item in warnings))
        missing_header = self._request("POST", "/api/warnings", body={"operation_ids": ["ReverseGeocode"]})
        self.assertEqual(missing_header.status, 200)

    def _request(self, method: str, path: str, body: dict | None = None, headers: dict | None = None):
        data = None if body is None else json.dumps(body).encode()
        request_headers = {"Content-Type": "application/json"} if body is not None else {}
        if headers:
            request_headers.update(headers)
        request = Request(f"http://127.0.0.1:{self.port}{path}", data=data, headers=request_headers, method=method)
        try:
            return urlopen(request, timeout=20)
        except HTTPError as exc:
            return exc


class MarkdownTests(unittest.TestCase):
    def test_readme_table_and_heading(self):
        html = render_markdown((ROOT / "README.md").read_text(encoding="utf-8"))
        self.assertIn("<h1>WorldMonitor open collector</h1>", html)
        self.assertIn("<code>fetched</code>", html)
        self.assertIn("<td>98</td>", html)
        self.assertNotIn("<script", html.lower())


class ArchiveExtractTests(unittest.TestCase):
    def test_basename_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "GetWingbitsStatus.json"
            source.write_text("{}", encoding="utf-8")
            archive = root / "snap.tar.gz"
            with tarfile.open(archive, "w:gz") as handle:
                handle.add(source, arcname="../../GetWingbitsStatus.json")
            dest = root / "out"
            names = extract_json_archive(archive, dest)
            self.assertEqual(names, ["GetWingbitsStatus.json"])
            self.assertTrue((dest / "GetWingbitsStatus.json").is_file())
            self.assertFalse((root.parent / "GetWingbitsStatus.json").exists())


if __name__ == "__main__":
    unittest.main()
