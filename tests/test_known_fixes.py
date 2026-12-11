"""Five source fixes on the 11 December local collector."""

from __future__ import annotations

import unittest
from http.cookiejar import CookieJar
from unittest.mock import patch

from wmcollect.cli import main
from wmcollect.endpoints import ECB_10Y, ECB_FX, open_calls
from wmcollect.httpclient import USER_AGENT, HttpClient, _should_retry
from wmcollect.models import Call, CallResult

DAILYMEM = {
    "https://msi.nga.mil/apology_objects/DailyMemIV.txt",
    "https://msi.nga.mil/apology_objects/DailyMemXII.txt",
    "https://msi.nga.mil/apology_objects/DailyMemLAN.txt",
    "https://msi.nga.mil/apology_objects/DailyMemPAC.txt",
    "https://msi.nga.mil/apology_objects/DailyMemARC.txt",
}


def _result(url: str, *, status: int, ok: bool, error: str | None, kind: str = "") -> CallResult:
    return CallResult(
        label="probe",
        requested_url=url,
        final_url=url,
        status=status,
        content_type="text/csv" if ok else "text/html",
        nbytes=10,
        truncated=False,
        content_kind=kind,
        sample={"ok": ok},
        ok=ok,
        error=error,
        retrieved_at="2026-12-11T00:00:00Z",
        robots="allowed",
    )


class KnownFixTests(unittest.TestCase):
    def test_fx_and_yield_keep_the_local_urls(self):
        calls = open_calls()
        self.assertEqual(calls["GetEcbFxRates"][0].url, ECB_FX)
        self.assertIn("lastNObservations=120", ECB_FX)
        self.assertNotIn("lastNObservations=8", ECB_FX)
        self.assertEqual(calls["GetEuYieldCurve"][0].url, ECB_10Y)
        self.assertIn("lastNObservations=120", ECB_10Y)
        self.assertNotIn("lastNObservations=8", ECB_10Y)

    def test_ciss_uses_equal_weight_sovereign_series(self):
        call = open_calls()["GetEuFsi"][0]
        self.assertIn("CISS/D.U2.Z0Z.4F.EC.SOV_EWN.IDX", call.url)
        self.assertNotIn("SS_CI", call.url)
        self.assertNotIn("4F_C_SOV", call.url)
        self.assertEqual(call.params["lastNObservations"], "6")
        self.assertEqual(call.params["format"], "csvdata")
        self.assertIn("sovereign", call.note.lower())

    def test_nga_text_files_are_sibling_calls(self):
        for operation in ("ListNavigationalWarnings", "GetCableHealth"):
            calls = open_calls()[operation]
            self.assertEqual(len(calls), 6)
            self.assertIn("broadcast-warn", calls[0].url)
            self.assertEqual({call.url for call in calls[1:]}, DAILYMEM)
            for call in calls:
                self.assertFalse(hasattr(call, "fallbacks"))
        cable = open_calls()["GetCableHealth"][0]
        self.assertIn("Not a submarine-cable health score", cable.note)

    def test_http_503_is_retried_with_the_same_request(self):
        failed = _result("https://data-api.ecb.europa.eu/x", status=503, ok=False, error="http_503")
        self.assertTrue(_should_retry(failed))
        ok = _result("https://data-api.ecb.europa.eu/x", status=200, ok=True, error=None, kind="dataset")
        self.assertFalse(_should_retry(ok))

        seen: list[str] = []

        class Client(HttpClient):
            def _attempt(self, call, secrets):
                seen.append(call.url)
                if len(seen) == 1:
                    return _result(call.url, status=503, ok=False, error="http_503")
                return _result(call.url, status=200, ok=True, error=None, kind="dataset")

        call = Call("GET", ECB_FX, "ecb_usd_eur")
        with patch("wmcollect.httpclient.time.sleep"):
            result = Client()._execute(call, None)
        self.assertTrue(result.ok)
        self.assertEqual(seen, [call.url, call.url])

    def test_local_limits_cookie_jar_and_only_flag(self):
        sanctions = open_calls()["SearchGdeltDocuments"][0]
        self.assertEqual(sanctions.params["maxrecords"], "250")
        tariff = open_calls()["GetBilateralTariff"][0]
        self.assertIn("/reporter/840/partner/000/", tariff.url)
        self.assertNotIn("/reporter/842/", tariff.url)
        minerals = {call.url for call in open_calls()["GetCriticalMinerals"]}
        self.assertIn("https://pubs.usgs.gov/publication/mcs2025", minerals)
        self.assertIn("https://pubs.usgs.gov/periodicals/mcs2025/mcs2025.pdf", minerals)
        client = HttpClient()
        self.assertIsInstance(client._cookie_jar, CookieJar)
        self.assertIn("worldmonitor-open-collector/0.1", USER_AGENT)
        self.assertIn("origin.cursor.com/git/hokching/tmp-3addbea462e62d26", USER_AGENT)

        with patch("wmcollect.cli.run_plans", return_value=[]) as run, patch("wmcollect.cli.write_report", return_value={}):
            code = main(["run", "--only", "GetEuFsi"])
        self.assertEqual(code, 0)
        plans = run.call_args.args[0]
        self.assertEqual([plan.row.operation_id for plan in plans], ["GetEuFsi"])


if __name__ == "__main__":
    unittest.main()
