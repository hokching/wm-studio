"""Snapshot studio: selection, windows, stored runs, and the existing collector."""

from __future__ import annotations

import io
import json
import os
import secrets
import tarfile
import tempfile
import threading
import time
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener, urlopen

from wmcollect.models import Outcome
from wmcollect.studio.archive import Studio, extract_json_archive
from wmcollect.studio.auth import PublicBindError, guard_bind, is_loopback_host, password_from_env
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
        analytics_doc = read_document(ROOT, "analytics-modules")
        self.assertFalse(analytics_doc["missing"])
        self.assertIn("What Changed? (Cross-Run Delta)", analytics_doc["text"])
        self.assertIn("Corporate Filings, Earnings & Insiders", analytics_doc["text"])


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
        body = page.read()
        self.assertIn(b"Snapshot studio", body)
        self.assertIn(b'data-view="operations"', body)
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


class _StopRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise HTTPError(req.full_url, code, msg, headers, fp)


class AuthTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.password = secrets.token_urlsafe(18)
        cls.log = io.StringIO()
        cls.calls: list[str] = []
        cls.work = Path(tempfile.mkdtemp(prefix="studio-auth-"))
        cls.studio = Studio(ROOT, work_dir=cls.work, env={})

        def watch(name, method):
            def wrapped(*args, **kwargs):
                cls.calls.append(name)
                return method(*args, **kwargs)

            return wrapped

        cls.studio.inventory = watch("inventory", cls.studio.inventory)
        cls.studio.list_runs = watch("list_runs", cls.studio.list_runs)
        cls.studio.warnings_for = watch("warnings_for", cls.studio.warnings_for)
        cls.studio.run_detail = watch("run_detail", cls.studio.run_detail)
        cls.studio.operation = watch("operation", cls.studio.operation)

        def fake_start(ids):
            cls.calls.append("start")
            return {"id": "auth-probe", "status": "running", "operation_ids": list(ids or [])}

        cls.studio.start = fake_start
        cls.httpd = bind_server(cls.studio, "127.0.0.1", 0, password=cls.password)

        def serve():
            with redirect_stdout(cls.log):
                cls.httpd.serve_forever()

        cls.thread = threading.Thread(target=serve, daemon=True)
        cls.thread.start()
        cls.port = cls.httpd.server_address[1]

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()

    def setUp(self):
        self.calls.clear()

    def test_public_bind_requires_a_password(self):
        self.assertTrue(is_loopback_host("127.0.0.1"))
        self.assertTrue(is_loopback_host("::1"))
        self.assertTrue(is_loopback_host("localhost"))
        self.assertTrue(is_loopback_host("127.0.0.2"))
        self.assertFalse(is_loopback_host("0.0.0.0"))
        self.assertFalse(is_loopback_host("::"))
        self.assertFalse(is_loopback_host("192.168.0.10"))
        self.assertFalse(is_loopback_host("example.test"))
        guard_bind("127.0.0.1", None)
        guard_bind("0.0.0.0", "configured")
        with self.assertRaises(PublicBindError):
            guard_bind("0.0.0.0", None)
        with self.assertRaises(PublicBindError):
            bind_server(self.studio, "0.0.0.0", 0, password=None)
        self.assertIsNone(password_from_env({"WM_STUDIO_PASSWORD": "  "}))
        self.assertEqual(password_from_env({"WM_STUDIO_PASSWORD": "configured"}), "configured")
        env = {key: value for key, value in os.environ.items() if key != "WM_STUDIO_PASSWORD"}
        with patch.dict(os.environ, env, clear=True):
            from wmcollect.cli import main

            code = main(["studio", "--host", "0.0.0.0", "--port", "9"])
        self.assertEqual(code, 2)
        message = str(PublicBindError("Refusing to listen on a non-loopback address without WM_STUDIO_PASSWORD."))
        self.assertNotIn("configured", message)

    def test_requests_without_a_session_do_not_read_or_fetch(self):
        favicon = (ROOT / "src" / "wmcollect" / "studio" / "static" / "favicon.svg").read_bytes()
        paths = [
            "/",
            "/static/app.js",
            "/static/app.css",
            "/static/map.js",
            "/static/dashboard.js",
            "/static/favicon.svg",
            "/api/dashboard",
            "/api/operations",
            "/api/runs",
            "/api/docs",
            "/api/docs/ten-ops-explained-md",
            "/api/runs/retest-2026-12-12",
            "/api/runs/retest-2026-12-12/operations/SearchGdeltDocuments",
        ]
        for path in paths:
            self.calls.clear()
            response = self._request("GET", path)
            body = response.read()
            self.assertEqual(response.status, 401, path)
            self.assertNotIn(b"studio-selected", body, path)
            self.assertNotIn(b"What the 10 local results mean", body, path)
            self.assertNotIn(b"GetWingbitsStatus", body, path)
            self.assertNotEqual(body, favicon)
            self.assertEqual(self.calls, [], path)
        page = self._request("GET", "/").read()
        self.assertIn(b'name="viewport"', page)
        self.assertIn(b'min-height: 48px', page)
        self.assertIn(b'type="password"', page)
        self.assertNotIn(b'data-view="operations"', page)
        self.calls.clear()
        refused = self._request("POST", "/api/runs", {"operation_ids": ["ListWorldBankIndicators"]})
        self.assertEqual(refused.status, 401)
        self.assertNotIn("start", self.calls)
        self.assertEqual(self.calls, [])
        self.calls.clear()
        warned = self._request("POST", "/api/warnings", {"operation_ids": ["SearchGdeltDocuments"]})
        self.assertEqual(warned.status, 401)
        self.assertEqual(self.calls, [])

    def test_password_is_not_logged_or_accepted_from_the_query(self):
        self._request("GET", "/api/operations?password=" + self.password)
        self._request("GET", "/api/runs", headers={"Cookie": "wmstudio_session=" + self.password})
        self.assertFalse(self.password in self.log.getvalue())
        self.assertEqual(self.calls, [])

    def test_wrong_password_is_rejected(self):
        wrong = secrets.token_urlsafe(12)
        response = self._request("POST", "/api/login", {"password": wrong})
        body = response.read().decode()
        self.assertEqual(response.status, 401)
        self.assertNotIn(wrong, body)
        self.assertNotIn(self.password, body)
        self.assertIsNone(response.headers.get("Set-Cookie"))
        form = self._form("/api/login", {"password": wrong})
        text = form.read().decode()
        self.assertEqual(form.status, 401)
        self.assertIn("That password was not accepted.", text)
        self.assertIn('type="password"', text)
        self.assertNotIn(wrong, text)
        self.assertNotIn(self.password, text)

    def test_session_can_read_and_start_a_fetch(self):
        response = self._request("POST", "/api/login", {"password": self.password})
        self.assertEqual(response.status, 200)
        headers = self._session(response)
        self.assertNotIn("Secure", response.headers.get("Set-Cookie"))
        page = self._request("GET", "/", headers=headers)
        self.assertEqual(page.status, 200)
        self.assertIn(b'data-view="operations"', page.read())
        script = self._request("GET", "/static/app.js", headers=headers)
        self.assertIn(b"studio-selected", script.read())
        catalog = json.loads(self._request("GET", "/api/operations", headers=headers).read())
        self.assertEqual(catalog["count"], 270)
        self.assertIn("inventory", self.calls)
        document = json.loads(self._request("GET", "/api/docs/ten-ops-explained-md", headers=headers).read())
        self.assertIn("What the 10 local results mean", document["text"])
        runs = json.loads(self._request("GET", "/api/runs", headers=headers).read())
        self.assertGreaterEqual(len(runs["runs"]), 2)
        self.calls.clear()
        started = self._request(
            "POST",
            "/api/runs",
            {"operation_ids": ["ListWorldBankIndicators"]},
            headers=headers,
        )
        self.assertEqual(started.status, 202)
        self.assertEqual(json.loads(started.read())["id"], "auth-probe")
        self.assertIn("start", self.calls)

    def test_form_login_sets_a_session_cookie(self):
        response = self._form("/api/login", {"password": self.password})
        self.assertEqual(response.status, 303)
        self.assertEqual(response.headers.get("Location"), "/")
        headers = self._session(response)
        catalog = json.loads(self._request("GET", "/api/operations", headers=headers).read())
        self.assertEqual(catalog["count"], 270)
        secure = self._request(
            "POST",
            "/api/login",
            {"password": self.password},
            headers={"X-Forwarded-Proto": "https"},
        )
        self.assertIn("Secure", secure.headers.get("Set-Cookie"))
        self.assertIn("HttpOnly", secure.headers.get("Set-Cookie"))

    def test_cross_site_login_does_not_start_a_session(self):
        response = self._request(
            "POST",
            "/api/login",
            {"password": self.password},
            headers={"Sec-Fetch-Site": "cross-site"},
        )
        self.assertEqual(response.status, 403)
        self.assertIsNone(response.headers.get("Set-Cookie"))
        follow = self._request("GET", "/api/operations")
        self.assertEqual(follow.status, 401)
        self.assertEqual(self.calls, [])

    def _session(self, response):
        raw = response.headers.get("Set-Cookie") or ""
        self.assertIn("HttpOnly", raw)
        self.assertIn("SameSite=Strict", raw)
        pair = raw.split(";", 1)[0]
        self.assertTrue(pair.startswith("wmstudio_session="))
        self.assertNotIn(self.password, raw)
        return {"Cookie": pair}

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

    def _form(self, path: str, fields: dict):
        data = urlencode(fields).encode()
        request = Request(
            f"http://127.0.0.1:{self.port}{path}",
            data=data,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            method="POST",
        )
        try:
            return build_opener(_StopRedirect).open(request, timeout=20)
        except HTTPError as exc:
            return exc


class DashboardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.work = Path(tempfile.mkdtemp(prefix="studio-dash-"))
        cls.studio = Studio(ROOT, work_dir=cls.work, env={})
        cls.httpd = bind_server(cls.studio, "127.0.0.1", 0)
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()
        cls.port = cls.httpd.server_address[1]

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()

    def test_dashboard_api_returns_grounded_layers_and_panels(self):
        with urlopen(f"http://127.0.0.1:{self.port}/api/dashboard", timeout=20) as resp:
            self.assertEqual(resp.status, 200)
            payload = json.loads(resp.read())
        self.assertFalse(payload["worldmonitor_called"])
        self.assertTrue(payload["local_dashboard"])
        self.assertEqual(payload["active_run_id"], "retest-2026-12-12")
        self.assertTrue(payload["generated_at_hkt"].endswith("HKT"))
        self.assertTrue(payload["snapshot_retrieved_hkt"].endswith("HKT"))
        self.assertEqual(payload["coverage"]["total_operations"], 270)
        self.assertEqual(payload["coverage"]["analogues"], 88)
        layers = payload["layers"]
        self.assertGreater(len(layers["advisories"]), 50)
        self.assertGreaterEqual(len(layers["chokepoints"]), 20)
        self.assertGreater(len(layers["earthquakes"]), 50)
        self.assertGreater(len(layers["naturalEvents"]), 100)
        self.assertGreater(len(layers["satellites"]), 10)
        panels = payload["panels"]
        self.assertGreater(len(panels["news"]), 50)
        self.assertGreater(len(panels["predictions"]["polymarket"]), 20)
        self.assertGreater(len(panels["cyber"]["kev"]), 20)
        self.assertGreater(len(panels["markets"]["yield_curve"]["points"]), 8)
        self.assertIsNotNone(panels["markets"]["national_debt"])
        self.assertFalse(panels["ai"]["ai_configured"])

    def test_dashboard_api_supports_run_switching(self):
        with urlopen(f"http://127.0.0.1:{self.port}/api/dashboard?run=repo-collector-2026-12-10", timeout=20) as resp:
            self.assertEqual(resp.status, 200)
            payload = json.loads(resp.read())
        self.assertEqual(payload["active_run_id"], "repo-collector-2026-12-10")
        self.assertIn("2026-12-10", payload["snapshot_retrieved_at"])

    def test_vendored_map_and_globe_assets_served(self):
        expected = [
            ("/static/vendor/globe.gl.min.js", "text/javascript"),
            ("/static/vendor/maplibre-gl.js", "text/javascript"),
            ("/static/vendor/maplibre-gl.css", "text/css"),
            ("/static/vendor/earth-night.jpg", "image/jpeg"),
            ("/static/vendor/earth-topology.png", "image/png"),
        ]
        for path, mime_prefix in expected:
            with urlopen(f"http://127.0.0.1:{self.port}{path}", timeout=20) as resp:
                self.assertEqual(resp.status, 200, path)
                self.assertTrue((resp.headers.get("Content-Type") or "").startswith(mime_prefix), path)
                self.assertGreater(len(resp.read()), 1024, path)


class StaticExportTests(unittest.TestCase):
    def test_export_static_builds_self_contained_cloudflare_bundle(self):
        from wmcollect.studio.export_static import export_static

        with tempfile.TemporaryDirectory(prefix="studio-static-") as tmp:
            out_dir = Path(tmp) / "dist"
            work_dir = Path(tmp) / "work"
            summary = export_static(ROOT, out_dir, work_dir=work_dir, include_run_bodies=False, include_docs=True, env={})
            self.assertFalse(summary["worldmonitor_called"])
            self.assertTrue(summary["static_export"])
            self.assertEqual(summary["active_run_id"], "retest-2026-12-12")
            self.assertTrue(summary["exported_at_hkt"].endswith("HKT"))
            self.assertEqual(summary["operation_bodies_exported"], 0)
            self.assertGreater(summary["docs_exported"], 5)

            index_html = (out_dir / "index.html").read_text(encoding="utf-8")
            self.assertIn("window.__WM_STATIC_MODE__ = true;", index_html)
            self.assertIn("/static/vendor/globe.gl.min.js", index_html)
            self.assertIn("/static/dashboard.js?v=", index_html)
            self.assertIn("/static/app.js?v=", index_html)
            self.assertTrue((out_dir / "_headers").is_file())
            self.assertTrue((out_dir / "_redirects").is_file())
            self.assertTrue((out_dir / "static" / "vendor" / "earth-night.jpg").is_file())

            dash = json.loads((out_dir / "api" / "dashboard.json").read_text(encoding="utf-8"))
            self.assertTrue(dash["static_export"])
            self.assertEqual(dash["active_run_id"], "retest-2026-12-12")

            alt_dash = json.loads((out_dir / "api" / "dashboard" / "repo-collector-2026-12-10.json").read_text(encoding="utf-8"))
            self.assertEqual(alt_dash["active_run_id"], "repo-collector-2026-12-10")

            ops = json.loads((out_dir / "api" / "operations.json").read_text(encoding="utf-8"))
            self.assertEqual(ops["count"], 270)

            runs = json.loads((out_dir / "api" / "runs.json").read_text(encoding="utf-8"))
            self.assertGreaterEqual(len(runs["runs"]), 2)
            self.assertTrue((out_dir / "api" / "runs" / "retest-2026-12-12.json").is_file())
            self.assertTrue((out_dir / "api" / "docs.json").is_file())
            self.assertTrue((out_dir / "api" / "docs" / "ten-ops-explained-md.json").is_file())

    def test_export_static_refuses_overwriting_repo_root(self):
        from wmcollect.studio.export_static import export_static

        with self.assertRaises(ValueError):
            export_static(ROOT, ROOT, work_dir=Path(tempfile.mkdtemp(prefix="studio-static-guard-")), env={})

    def test_cli_export_static_runs_cleanly(self):
        from wmcollect.cli import main

        with tempfile.TemporaryDirectory(prefix="studio-cli-export-") as tmp:
            out_dir = Path(tmp) / "site"
            work_dir = Path(tmp) / "work"
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = main(["export-static", "--out", str(out_dir), "--work-dir", str(work_dir), "--no-run-bodies", "--no-docs"])
            self.assertEqual(code, 0)
            self.assertIn("Exported static WM Studio", buf.getvalue())
            self.assertTrue((out_dir / "api" / "dashboard.json").is_file())

    def test_archive_snapshot_dir_and_prunes_old_runs(self):
        from wmcollect.studio.snapshot_archive import archive_snapshot_dir

        with tempfile.TemporaryDirectory(prefix="studio-archive-hist-") as tmp:
            snaps = Path(tmp) / "snaps"
            runs = Path(tmp) / "runs"
            snaps.mkdir()
            (snaps / "ListEarthquakes.json").write_text(
                json.dumps({"worldmonitor_operation_id": "ListEarthquakes", "status": "fetched", "retrieved_at": "2026-12-27T05:00:00Z", "calls": []}),
                encoding="utf-8",
            )
            # Existing non-live folder should never be pruned
            (runs / "keep-me").mkdir(parents=True)
            r1 = archive_snapshot_dir(snaps, runs, now=datetime(2026, 12, 25, 0, 0, tzinfo=timezone.utc), keep=2)
            r2 = archive_snapshot_dir(snaps, runs, now=datetime(2026, 12, 26, 0, 0, tzinfo=timezone.utc), keep=2)
            r3 = archive_snapshot_dir(snaps, runs, now=datetime(2026, 12, 27, 0, 0, tzinfo=timezone.utc), keep=2)
            self.assertEqual(r1["run_id"], "live-20261225-0000")
            self.assertEqual(r2["run_id"], "live-20261226-0000")
            self.assertEqual(r3["run_id"], "live-20261227-0000")
            self.assertEqual(r3["pruned"], ["live-20261225-0000"])
            self.assertTrue((runs / "keep-me").is_dir())
            self.assertFalse((runs / "live-20261225-0000").exists())
            manifest = json.loads((runs / "live-20261227-0000" / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["origin"], "fetch")
            self.assertEqual(manifest["status"], "complete")
            self.assertEqual(manifest["completed"], 1)
            self.assertIn("HKT", manifest["title"])

    def test_inventory_and_dashboard_expose_latest_keyed_run(self):
        from wmcollect.keyed import key_specs
        from wmcollect.studio.archive import Studio
        from wmcollect.studio.dashboard import build_dashboard
        from wmcollect.studio.snapshot_archive import archive_snapshot_dir

        with tempfile.TemporaryDirectory(prefix="studio-live-overlay-") as tmp:
            work_dir = Path(tmp) / "work"
            snaps = Path(tmp) / "snaps"
            snaps.mkdir()
            (snaps / "ListFireDetections.json").write_text(
                json.dumps({
                    "worldmonitor_operation_id": "ListFireDetections",
                    "source_name": "NASA FIRMS",
                    "status": "fetched",
                    "retrieved_at": "2026-12-27T10:45:00Z",
                    "calls": [{
                        "label": "firms_box",
                        "ok": True,
                        "status": 200,
                        "sample": "latitude,longitude,bright_ti4,acq_date,acq_time,satellite,instrument,confidence,frp\n34.1,-118.2,330.0,2026-12-27,1000,N20,VIIRS,high,65.2\n",
                    }],
                }),
                encoding="utf-8",
            )
            (snaps / "ListAirQualityData.json").write_text(
                json.dumps({
                    "worldmonitor_operation_id": "ListAirQualityData",
                    "source_name": "OpenAQ v3",
                    "status": "fetched",
                    "retrieved_at": "2026-12-27T10:45:00Z",
                    "calls": [{
                        "label": "openaq_locations",
                        "ok": True,
                        "status": 200,
                        "sample": {"results": [{"id": 3, "name": "NMA - Nima", "country": {"name": "Ghana"}, "provider": {"name": "OpenAQ"}, "coordinates": {"latitude": 5.58, "longitude": -0.20}, "sensors": [{"name": "pm25"}]}]},
                    }],
                }),
                encoding="utf-8",
            )
            archive_snapshot_dir(snaps, work_dir / "runs", now=datetime(2026, 12, 27, 10, 45, tzinfo=timezone.utc), keep=5)
            studio = Studio(ROOT, work_dir=work_dir, env={})
            inv = studio.inventory()
            self.assertEqual(inv["latest_collector_run_id"], "live-20261227-1045")
            firms = next(o for o in inv["operations"] if o["operation_id"] == "ListFireDetections")
            self.assertEqual(firms["collector_status"], "fetched")
            self.assertEqual(firms["missing_keys"], [])
            self.assertEqual(firms["latest_run_id"], "live-20261227-1045")
            self.assertTrue(firms["has_stored_data"])

            dash = build_dashboard(studio, run_id="live-20261227-1045")
            self.assertEqual(len(dash["layers"]["fires"]), 1)
            self.assertEqual(len(dash["layers"]["airQuality"]), 1)
            self.assertGreater(len(dash["panels"]["collected_ops"]), 100)
            self.assertLess(dash["coverage"]["needs_key"], 61)

            # Switching to a full historical run (>=50 ops) must stay pure and not backfill newer live ops
            hist = build_dashboard(studio, run_id="retest-2026-12-12")
            self.assertEqual(hist["active_run_id"], "retest-2026-12-12")
            self.assertEqual(len(hist["layers"]["fires"]), 0)
            self.assertEqual(len(hist["layers"]["airQuality"]), 0)
            self.assertIn("2026-12-12", hist["snapshot_retrieved_at"])

        # Verify the 3 fixed keyed collector specs
        specs = key_specs()
        eia_calls = specs["GetEnergyCapacity"].build({"EIA_API_KEY": "k"})
        self.assertEqual(eia_calls[0].params.get("frequency"), "monthly")
        radar_calls = specs["ListInternetDdosAttacks"].build({"CLOUDFLARE_API_TOKEN": "t"})
        self.assertTrue(radar_calls[0].url.endswith("/attacks/layer3/top/locations/target"))
        self.assertEqual(radar_calls[0].params.get("dateRange"), "7d")
        ember_calls = specs["GetCountryEnergyProfile"].build({"EMBER_API_KEY": "ek"})
        self.assertEqual(ember_calls[0].params.get("api_key"), "ek")
        self.assertIsNone(ember_calls[0].headers)

    def test_op_sets_partition_catalog_and_archive_labels(self):
        from wmcollect.catalog import load_catalog
        from wmcollect.classify import build_plans
        from wmcollect.opsets import SLOW_OPS, filter_plans_by_op_set
        from wmcollect.studio.dashboard import _pick_default_runs
        from wmcollect.studio.snapshot_archive import archive_snapshot_dir

        rows = load_catalog(ROOT / "catalog" / "worldmonitor-free-alternatives.csv")
        plans = build_plans(rows, {})
        all_ids = {p.row.operation_id for p in plans}
        self.assertTrue(SLOW_OPS.issubset(all_ids), f"Unknown SLOW_OPS: {SLOW_OPS - all_ids}")

        fast_plans = filter_plans_by_op_set(plans, "fast")
        slow_plans = filter_plans_by_op_set(plans, "slow")
        all_plans = filter_plans_by_op_set(plans, "all")
        self.assertEqual(len(slow_plans), len(SLOW_OPS))
        self.assertEqual(len(fast_plans) + len(slow_plans), len(all_plans))
        self.assertEqual({p.row.operation_id for p in fast_plans} & {p.row.operation_id for p in slow_plans}, set())

        with tempfile.TemporaryDirectory(prefix="studio-opset-arch-") as tmp:
            snaps = Path(tmp) / "snaps"
            runs = Path(tmp) / "runs"
            snaps.mkdir()
            (snaps / "ListEarthquakes.json").write_text(
                json.dumps({"worldmonitor_operation_id": "ListEarthquakes", "status": "fetched", "retrieved_at": "2026-12-31T02:00:00Z", "calls": []}),
                encoding="utf-8",
            )
            r_fast = archive_snapshot_dir(snaps, runs, now=datetime(2026, 12, 31, 2, 0, tzinfo=timezone.utc), op_set="fast")
            r_slow = archive_snapshot_dir(snaps, runs, now=datetime(2026, 12, 31, 2, 5, tzinfo=timezone.utc), op_set="slow")
            self.assertEqual(r_fast["run_id"], "live-20261231-0200-fast")
            self.assertIn("[fast]", r_fast["manifest"]["title"])
            self.assertEqual(r_fast["manifest"]["op_set"], "fast")
            self.assertEqual(r_slow["run_id"], "live-20261231-0205-slow")
            self.assertIn("[slow]", r_slow["manifest"]["title"])
            self.assertEqual(r_slow["manifest"]["op_set"], "slow")

        # _pick_default_runs should prefer >=100-op fast/all runs over a 23-op slow run
        default_coll, _ = _pick_default_runs([
            {"id": "live-20261231-0300-slow", "origin": "fetch", "status": "complete", "operation_count": 23},
            {"id": "live-20261231-0200-fast", "origin": "fetch", "status": "complete", "operation_count": 141},
            {"id": "retest-2026-12-12", "origin": "reference", "status": "stored", "operation_count": 117},
        ])
        self.assertEqual(default_coll, "live-20261231-0200-fast")

    def test_analytics_suite_extractors_and_cross_run_diff(self):
        from wmcollect import endpoints
        from wmcollect.studio.archive import Studio
        from wmcollect.studio.dashboard import build_dashboard
        from wmcollect.studio.snapshot_archive import archive_snapshot_dir

        # CFTC Socrata endpoint must sort descending by report date
        self.assertIn("$order=report_date_as_yyyy_mm_dd%20DESC", endpoints.CFTC)

        def write_run(base_dir: Path, btc_price: float, brent: float, hk_ddos: float, pm_yes: float, retrieved: str) -> None:
            base_dir.mkdir(parents=True, exist_ok=True)
            # Create >= 100 synthetic ops so both runs qualify as full/fast comparable runs
            for idx in range(95):
                (base_dir / f"SyntheticOp{idx}.json").write_text(
                    json.dumps({"worldmonitor_operation_id": f"SyntheticOp{idx}", "status": "fetched", "retrieved_at": retrieved, "calls": []}),
                    encoding="utf-8",
                )
            docs = {
                "ListCryptoQuotes": {
                    "calls": [{"label": "coinpaprika_btc", "ok": True, "status": 200, "sample": {"symbol": "BTC", "name": "Bitcoin", "quotes": {"USD": {"price": btc_price, "percent_change_24h": 1.2, "percent_change_7d": 2.5, "market_cap": 1.7e12, "ath_price": 126000}}}}],
                },
                "GetEnergyPrices": {
                    "calls": [{"label": "eia_rbrte", "ok": True, "status": 200, "sample": {"response": {"data": [
                        {"series": "RBRTE", "series-description": "Europe Brent Spot", "period": "2026-12-29", "value": str(brent), "units": "$/BBL"},
                        {"series": "RBRTE", "series-description": "Europe Brent Spot", "period": "2026-12-24", "value": "90.11", "units": "$/BBL"},
                    ]}}}],
                },
                "GetCustomsRevenue": {
                    "calls": [{"label": "treasury_mts_customs", "ok": True, "status": 200, "sample": {"data": [
                        {"record_date": "2026-11-30", "classification_desc": "Customs Duties", "current_month_rcpt_outly_amt": "19903224272.34", "current_fytd_rcpt_outly_amt": "39120452732.52", "prior_fytd_rcpt_outly_amt": "62109453102.17"},
                    ]}}],
                },
                "GetCotPositioning": {
                    "calls": [{"label": "cftc_cot", "ok": True, "status": 200, "sample": {"lines": [
                        '"market_and_exchange_names","report_date_as_yyyy_mm_dd","open_interest_all","noncomm_positions_long_all","noncomm_positions_short_all","comm_positions_long_all","comm_positions_short_all"',
                        '"GOLD - COMMODITY EXCHANGE INC.","2026-12-22T00:00:00.000","450000","250000","100000","150000","310000"',
                        '"E-MINI S&P 500 - CHICAGO MERCANTILE EXCHANGE","2026-12-22T00:00:00.000","2100000","350000","490000","1500000","1350000"',
                    ]}}],
                },
                "ListInternetDdosAttacks": {
                    "calls": [
                        {"label": "radar_l3", "ok": True, "status": 200, "sample": {"result": {"top_0": [
                            {"targetCountryAlpha2": "HK", "targetCountryName": "Hong Kong", "value": str(hk_ddos), "rank": 1},
                            {"targetCountryAlpha2": "TW", "targetCountryName": "Taiwan", "value": "4.26", "rank": 2},
                        ]}}},
                        {"label": "radar_l7_target", "ok": True, "status": 200, "sample": {"result": {"top_0": [
                            {"targetCountryAlpha2": "US", "targetCountryName": "United States", "value": "28.5", "rank": 1},
                            {"targetCountryAlpha2": "HK", "targetCountryName": "Hong Kong", "value": "6.1", "rank": 2},
                        ]}}},
                        {"label": "radar_l3_protocol", "ok": True, "status": 200, "sample": {"result": {"summary_0": {"UDP": "88.4", "TCP": "10.2", "ICMP": "1.4"}}}},
                        {"label": "radar_l3_vector", "ok": True, "status": 200, "sample": {"result": {"summary_0": {"mirai": "52.1", "syn_flood": "9.8"}}}},
                    ],
                },
                "ListCyberThreats": {
                    "calls": [
                        {"label": "ransomware_live", "ok": True, "status": 200, "sample": [
                            {"victim": "Example APAC Corp", "group": "Paradox", "country": "HK", "activity": "Finance", "data_size": "12 GB", "discovered": "2027-01-01T01:00:00Z", "url": "https://www.ransomware.live/id/1"},
                            {"victim": "Onion Only Test", "group": "osiris", "country": "US", "activity": "Tech", "discovered": "2027-01-01T02:00:00Z", "url": "http://badexample.onion/post"},
                        ]},
                        {"label": "abusech_feodo_c2", "ok": True, "status": 200, "sample": [
                            {"ip_address": "198.51.100.10", "port": 8080, "status": "online", "malware": "Emotet", "country": "US", "as_name": "TEST-ASN", "last_online": "2027-01-01"},
                        ]},
                        {"label": "hkcert_alerts_rss", "ok": True, "status": 200, "sample": "<rss><channel><item><title>HKCERT Critical Patch Alert</title><link>https://www.hkcert.org/alert/1</link><pubDate>Fri, 01 Jan 2027 08:00:00 +0800</pubDate></item></channel></rss>"},
                        {"label": "hksar_gov_press_rss", "ok": True, "status": 200, "sample": "<rss><channel><item><title>PCPD investigates hospital data breach incident</title><link>https://www.info.gov.hk/gia/cyber1</link><pubDate>Tue, 29 Dec 2026 12:00:00 +0800</pubDate></item><item><title>Red flag hoisted at Silverstrand Beach</title><link>https://www.info.gov.hk/gia/beach1</link><pubDate>Fri, 01 Jan 2027 09:00:00 +0800</pubDate></item></channel></rss>"},
                        {"label": "hkma_press_rss", "ok": True, "status": 200, "sample": "<rss><channel><item><title>Joint Task Force on A.I.-driven Cyber Risks releases public resources</title><link>https://www.hkma.gov.hk/press/1</link><pubDate>Wed, 30 Dec 2026 00:00:00 +0800</pubDate></item><item><title>Monetary Statistics for November 2026</title><link>https://www.hkma.gov.hk/press/2</link><pubDate>Thu, 31 Dec 2026 00:00:00 +0800</pubDate></item></channel></rss>"},
                        {"label": "hkcert_news_rss", "ok": True, "status": 200, "sample": "<rss><channel><item><title>Phishing emails use real customer booking data</title><link>https://www.hkcert.org/news/1</link><pubDate>Thu, 31 Dec 2026 00:00:00 +0800</pubDate></item></channel></rss>"},
                        {"label": "bleepingcomputer_rss", "ok": True, "status": 200, "sample": "<rss><channel><item><title>Major Zero-Day Exploited</title><link>https://www.bleepingcomputer.com/news/1</link><pubDate>Thu, 31 Dec 2026 20:00:00 +0000</pubDate></item></channel></rss>"},
                        {"label": "thehackernews_rss", "ok": True, "status": 200, "sample": {"lines": [
                            '<?xml version="1.0" encoding="UTF-8"?>',
                            "<rss><channel>",
                            "<item><title>iOS Malware Campaign Hits Hong Kong Users</title><link>https://thehackernews.com/2027/01/hk-ios.html</link><pubDate>Fri, 01 Jan 2027 11:00:00 +0000</pubDate><description><![CDATA[<p>Stealer targets &amp; exfiltrates keys.</p>]]></description></item>",
                            "<item><title>Truncated trailing item without closing",
                        ], "line_count_in_sample": 4, "complete": False}},
                        {"label": "darkreading_rss", "ok": True, "status": 200, "sample": "<rss><channel><item><title>[VIRTUAL EVENT] Sponsored Webinar</title><link>https://www.darkreading.com/webinar</link><pubDate>Wed, 10 Feb 2027 00:00:00 +0000</pubDate></item><item><title>APAC Financial Centers Face Breach Wave</title><link>https://www.darkreading.com/apac-breach</link><pubDate>Fri, 01 Jan 2027 06:00:00 +0000</pubDate></item></channel></rss>"},
                        {"label": "therecord_rss", "ok": True, "status": 200, "sample": "<rss><channel><item><title>State Websites Taken Offline After Hacks</title><link>https://therecord.media/state-hacks</link><pubDate>Fri, 01 Jan 2027 02:00:00 +0000</pubDate></item></channel></rss>"},
                    ],
                },
                "GetCountryEnergyProfile": {
                    "calls": [{"label": "ember_generation", "ok": True, "status": 200, "sample": {"data": [
                        {"entity": "United States", "date": "2023", "series": "Demand", "generation_twh": 4272.81, "share_of_generation_pct": 100.4},
                        {"entity": "United States", "date": "2023", "series": "Clean", "generation_twh": 1739.61, "share_of_generation_pct": 40.89},
                        {"entity": "United States", "date": "2025", "series": "Demand", "generation_twh": 4532.14, "share_of_generation_pct": 100.3},
                        {"entity": "United States", "date": "2025", "series": "Clean", "generation_twh": 1943.58, "share_of_generation_pct": 43.0},
                        {"entity": "United States", "date": "2025", "series": "Wind and solar", "generation_twh": 853.21, "share_of_generation_pct": 18.88},
                        {"entity": "United States", "date": "2025", "series": "Fossil", "generation_twh": 2576.21, "share_of_generation_pct": 57.0},
                    ]}}],
                },
                "GetOceanIceData": {
                    "calls": [
                        {"label": "nsidc_arctic_extent_daily", "ok": True, "status": 200, "sample": {"lines": [
                            "Year, Month, Day, Extent, Missing, Source",
                            "2026, 12, 28, 11.900, 0.0, NSIDC",
                            "2026, 12, 29, 11.952, 0.0, NSIDC",
                        ]}},
                        {"label": "nsidc_arctic_climatology", "ok": True, "status": 200, "sample": "DOY, Average Extent, Std Deviation, 10th, 25th, 50th, 75th, 90th\n363, 13.518, 0.440, 12.969, 13.200, 13.500, 13.800, 14.000\n"},
                    ],
                },
                "ListPredictionMarkets": {
                    "calls": [{"label": "polymarket_markets", "ok": True, "status": 200, "sample": [
                        {"question": "Will Fed cut 25bps?", "outcomePrices": json.dumps([str(pm_yes), str(1 - pm_yes)]), "outcomes": '["Yes","No"]', "volumeNum": 5000000, "slug": "fed-cut"},
                        {"question": "Novelty 0.1% meme bet?", "outcomePrices": '["0.001","0.999"]', "outcomes": '["Yes","No"]', "volumeNum": 9000000, "slug": "meme"},
                    ]}],
                },
                "ListEarningsCalendar": {
                    "calls": [{"label": "finnhub_earnings", "ok": True, "status": 200, "sample": {"earningsCalendar": [
                        {"symbol": "SNX", "date": "2027-01-08", "hour": "bmo", "quarter": 4, "year": 2026, "epsEstimate": 3.55, "revenueEstimate": 22470000000},
                    ]}}],
                },
                "GetInsiderTransactions": {
                    "calls": [{"label": "sec_form4_current", "ok": True, "status": 200, "sample": """<feed>
                        <entry><title>4 - Musk Elon (0001494730) (Reporting)</title><link href="https://www.sec.gov/1"/><summary>Filed: 2026-12-30 AccNo: 0001104659-26-141783</summary><updated>2026-12-30T21:45:09-05:00</updated></entry>
                        <entry><title>4 - SPACE EXPLORATION TECHNOLOGIES CORP (0001181412) (Issuer)</title><link href="https://www.sec.gov/1"/><summary>Filed: 2026-12-30 AccNo: 0001104659-26-141783</summary><updated>2026-12-30T21:45:09-05:00</updated></entry>
                    </feed>"""}],
                },
                "ListMaterialEvents": {
                    "calls": [{"label": "sec_8k_current", "ok": True, "status": 200, "sample": """<feed>
                        <entry><title>8-K - Acme Corp (0001838163) (Filer)</title><link href="https://www.sec.gov/2"/><summary>Filed: 2026-12-30 AccNo: 0001493152-26-058915 &lt;br&gt;Item 1.01: Entry into a Material Definitive Agreement</summary><updated>2026-12-30T21:00:00-05:00</updated></entry>
                    </feed>"""}],
                },
                "ListEarthquakes": {
                    "calls": [{"label": "usgs_fdsn", "ok": True, "status": 200, "sample": {"features": [
                        {"id": "us_taiwan_1", "properties": {"mag": 5.6, "place": "40 km E of Hualien, Taiwan", "time": 1798675200000, "url": "https://usgs.gov/1"}, "geometry": {"coordinates": [121.8, 24.0, 18.0]}},
                    ]}}],
                },
            }
            for op_id, body in docs.items():
                (base_dir / f"{op_id}.json").write_text(
                    json.dumps({"worldmonitor_operation_id": op_id, "status": "fetched", "retrieved_at": retrieved, **body}),
                    encoding="utf-8",
                )

        with tempfile.TemporaryDirectory(prefix="studio-analytics-") as tmp:
            work_dir = Path(tmp) / "work"
            s1, s2 = Path(tmp) / "s1", Path(tmp) / "s2"
            write_run(s1, btc_price=87100.0, brent=90.11, hk_ddos=40.0, pm_yes=0.45, retrieved="2026-12-27T10:45:00Z")
            write_run(s2, btc_price=88100.0, brent=88.09, hk_ddos=65.29, pm_yes=0.55, retrieved="2026-12-31T07:36:00Z")
            archive_snapshot_dir(s1, work_dir / "runs", now=datetime(2026, 12, 27, 10, 45, tzinfo=timezone.utc), keep=5)
            archive_snapshot_dir(s2, work_dir / "runs", now=datetime(2026, 12, 31, 7, 36, tzinfo=timezone.utc), op_set="fast", keep=5)

            studio = Studio(ROOT, work_dir=work_dir, env={})
            dash = build_dashboard(studio)
            panels = dash["panels"]

            # #1 Cross-run diff
            diff_md = panels["diff"]["prior"]
            self.assertIsNotNone(diff_md)
            self.assertEqual(diff_md["baseline_run_id"], "live-20261227-1045")
            btc_m = next(m for m in diff_md["metrics"] if m["label"] == "BTC / USD")
            self.assertEqual(btc_m["delta"], 1000.0)
            self.assertEqual(len(diff_md["pm_movers"]), 1)
            self.assertEqual(diff_md["pm_movers"][0]["delta_pp"], 10.0)

            # #2 CFTC COT + EIA deltas
            cot = panels["markets"]["cot"]
            self.assertEqual(cot["latest_report_date"], "2026-12-22")
            self.assertFalse(cot["stale_warning"])
            gold = next(c for c in cot["contracts"] if c["label"] == "GOLD")
            self.assertEqual(gold["spec_net"], 150000)
            brent_row = next(e for e in panels["macro"]["energy"] if e["series"] == "RBRTE")
            self.assertEqual(brent_row["delta"], -2.02)

            # #3 HK / APAC Corridor Watch
            self.assertEqual(panels["apac"]["hk_ddos_pct"], 65.29)
            self.assertEqual(panels["apac"]["tw_ddos_pct"], 4.26)
            self.assertEqual(len(panels["apac"]["earthquakes"]), 1)

            # #4 Ember + NSIDC Arctic Sea Ice + Customs YoY
            self.assertEqual(panels["macro"]["ember"]["latest"]["clean_pct"], 43.0)
            self.assertAlmostEqual(panels["macro"]["arctic_ice"]["anomaly_m_km2"], -1.566, places=3)
            self.assertTrue(panels["macro"]["arctic_ice"]["below_10th"])
            self.assertEqual(panels["macro"]["customs"]["fytd_yoy_pct"], -37.0)

            # #5 Signal-to-noise Polymarket filter + Cloudflare L3/L7 DDoS & Hacking Intel
            self.assertEqual(len(panels["predictions"]["contested"]), 1)
            self.assertEqual(panels["predictions"]["filtered_out_count"], 1)
            self.assertEqual(panels["cyber"]["ddos_targets"][0]["alpha2"], "HK")
            self.assertEqual(panels["cyber"]["ddos_l7_targets"][0]["alpha2"], "US")
            self.assertEqual(panels["cyber"]["ddos_l3_protocols"][0]["label"], "UDP")
            self.assertEqual(panels["cyber"]["ddos_l3_vectors"][0]["key"], "mirai")
            hack = panels["cyber"]["hacking"]
            self.assertEqual(hack["ransomware_total"], 2)
            self.assertEqual(hack["ransomware"][0]["url"], "https://www.ransomware.live/id/1")
            self.assertEqual(hack["ransomware"][1]["url"], "")  # .onion links must never be exposed
            self.assertEqual(hack["botnet_online"], 1)
            self.assertEqual(len(hack["hkcert"]), 1)
            self.assertEqual(len(hack["hk_notices"]), 3)
            self.assertEqual([h["agency"] for h in hack["hk_notices"]], ["HKCERT", "HKMA", "HK Gov"])
            self.assertEqual(len(hack["breach_news"]), 4)
            self.assertEqual(
                [item["source"] for item in hack["breach_news"]],
                ["The Hacker News", "Dark Reading", "The Record", "BleepingComputer"],
            )
            self.assertEqual(hack["breach_news"][0]["title"], "iOS Malware Campaign Hits Hong Kong Users")
            self.assertEqual(hack["breach_news"][0]["summary"], "Stealer targets & exfiltrates keys.")
            self.assertEqual(panels["apac"]["hk_l7_ddos_pct"], 6.1)
            self.assertEqual(len(panels["apac"]["apac_ransomware"]), 1)
            self.assertEqual(len(panels["apac"]["hkcert"]), 1)
            self.assertEqual(len(panels["apac"]["hk_notices"]), 3)

            # #6 Corporate Radar (Earnings + paired Form 4 + 8-K Item parsing)
            self.assertEqual(panels["corporate"]["earnings"][0]["symbol"], "SNX")
            self.assertEqual(panels["corporate"]["insiders"][0]["reporter"], "Musk Elon")
            self.assertEqual(panels["corporate"]["insiders"][0]["issuer"], "SPACE EXPLORATION TECHNOLOGIES CORP")
            self.assertTrue(panels["corporate"]["filings_8k"][0]["high_impact"])
            self.assertIn("1.01", panels["corporate"]["filings_8k"][0]["item_codes"])

    def test_rss_dict_lines_truncated_and_rdf(self):
        from wmcollect.studio.dashboard import _parse_rss_or_atom

        # Truncated Atom feed stored as dict-lines
        atom_sample = {
            "lines": [
                '<feed xmlns="http://www.w3.org/2005/Atom">',
                '<entry><title>Advisory &#8217;27</title><link href="https://example.test/a1"/><updated>2027-01-01T08:00:00Z</updated><summary>&lt;p&gt;Body&lt;/p&gt;</summary></entry>',
                '<entry><title>Cut off mid-entry',
            ],
            "complete": False,
        }
        atom_items = _parse_rss_or_atom(atom_sample, "Atom Test", "cyber", limit=10)
        self.assertEqual(len(atom_items), 1)
        self.assertEqual(atom_items[0]["title"], "Advisory ’27")
        self.assertEqual(atom_items[0]["url"], "https://example.test/a1")
        self.assertEqual(atom_items[0]["summary"], "Body")

        # RSS 1.0 RDF namespaced feed (e.g. JPCERT/CC)
        rdf_xml = (
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#" '
            'xmlns="http://purl.org/rss/1.0/" xmlns:dc="http://purl.org/dc/elements/1.1/">'
            '<item rdf:about="https://jpcert.example/1">'
            '<title>JPCERT Alert</title><link>https://jpcert.example/1</link>'
            '<dc:date>2027-01-01T09:00:00+09:00</dc:date>'
            '<description>Patch immediately</description></item></rdf:RDF>'
        )
        rdf_items = _parse_rss_or_atom(rdf_xml, "JPCERT/CC", "cyber", limit=10)
        self.assertEqual(len(rdf_items), 1)
        self.assertEqual(rdf_items[0]["title"], "JPCERT Alert")
        self.assertEqual(rdf_items[0]["url"], "https://jpcert.example/1")
        self.assertEqual(rdf_items[0]["published_hkt"], "2027-01-01 08:00 HKT")


if __name__ == "__main__":
    unittest.main()
