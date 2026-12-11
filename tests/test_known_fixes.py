"""The five source fixes: NGA text fallbacks, ECB 503 retry, and the CISS sovereign key."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from wmcollect.endpoints import ECB_10Y, ECB_CISS_SOVEREIGN, ECB_FX, open_calls
from wmcollect.httpclient import HttpClient, _should_retry
from wmcollect.models import Call, CallResult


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
    def test_fx_and_yield_urls_are_unchanged(self):
        calls = open_calls()
        self.assertEqual(calls["GetEcbFxRates"][0].url, ECB_FX)
        self.assertIn("lastNObservations=8", ECB_FX)
        self.assertEqual(calls["GetEuYieldCurve"][0].url, ECB_10Y)
        self.assertIn("lastNObservations=8", ECB_10Y)
        self.assertIn("retried with this same URL", calls["GetEcbFxRates"][0].note)
        self.assertIn("retried with this same URL", calls["GetEuYieldCurve"][0].note)

    def test_ciss_uses_equal_weight_sovereign_series(self):
        call = open_calls()["GetEuFsi"][0]
        self.assertEqual(call.url, ECB_CISS_SOVEREIGN)
        self.assertIn("D.U2.Z0Z.4F.EC.SOV_EWN.IDX", call.url)
        self.assertNotIn("SS_CI", call.url)
        self.assertNotIn("4F_C_SOV", call.url)
        self.assertEqual(call.params["lastNObservations"], "6")
        self.assertEqual(call.params["format"], "csvdata")
        self.assertIn("2 May 2025", call.note)
        self.assertIn("sovereign", call.note.lower())

    def test_nga_json_falls_back_to_the_five_official_text_files(self):
        expected = {
            "https://msi.nga.mil/apology_objects/DailyMemIV.txt",
            "https://msi.nga.mil/apology_objects/DailyMemXII.txt",
            "https://msi.nga.mil/apology_objects/DailyMemLAN.txt",
            "https://msi.nga.mil/apology_objects/DailyMemPAC.txt",
            "https://msi.nga.mil/apology_objects/DailyMemARC.txt",
        }
        for operation in ("ListNavigationalWarnings", "GetCableHealth"):
            call = open_calls()[operation][0]
            self.assertIn("broadcast-warn", call.url)
            self.assertEqual({item.url for item in call.fallbacks}, expected)
        cable = open_calls()["GetCableHealth"][0]
        self.assertIn("Not a submarine-cable health score", cable.note)

    def test_ecb_503_is_retried_and_nga_503_is_not(self):
        failed = _result("https://data-api.ecb.europa.eu/x", status=503, ok=False, error="http_503")
        self.assertTrue(_should_retry("data-api.ecb.europa.eu", failed))
        self.assertFalse(_should_retry("msi.nga.mil", failed))
        ok = _result("https://data-api.ecb.europa.eu/x", status=200, ok=True, error=None, kind="dataset")
        self.assertFalse(_should_retry("data-api.ecb.europa.eu", ok))

    def test_ecb_503_retries_the_same_request(self):
        seen: list[str] = []

        class Client(HttpClient):
            def _attempt(self, call, secrets):
                seen.append(call.url)
                if len(seen) == 1:
                    return _result(call.url, status=503, ok=False, error="http_503")
                return _result(call.url, status=200, ok=True, error=None, kind="dataset")

        call = Call("GET", "https://data-api.ecb.europa.eu/service/data/EXR/D.USD.EUR.SP00.A", "ecb_usd_eur")
        with patch("wmcollect.httpclient.time.sleep"):
            result = Client()._execute(call, None)
        self.assertTrue(result.ok)
        self.assertEqual(seen, [call.url, call.url])

    def test_failed_primary_fetches_fallbacks_and_success_does_not(self):
        fallback = Call("GET", "https://msi.nga.mil/apology_objects/DailyMemIV.txt", "nga_dailymem_iv")
        primary = Call(
            "GET",
            "https://msi.nga.mil/api/publications/broadcast-warn",
            "nga_broadcast_warnings",
            fallbacks=(fallback,),
        )
        attempted: list[str] = []

        class Client(HttpClient):
            def __init__(self, primary_ok: bool) -> None:
                super().__init__()
                self.primary_ok = primary_ok

            def _attempt(self, call, secrets):
                attempted.append(call.url)
                if "broadcast-warn" in call.url:
                    return _result(call.url, status=200 if self.primary_ok else 503, ok=self.primary_ok, error=None if self.primary_ok else "http_503", kind="dataset" if self.primary_ok else "")
                return _result(call.url, status=200, ok=True, error=None, kind="dataset")

        with patch("wmcollect.httpclient.time.sleep"):
            failed = Client(False).fetch(primary)
        self.assertEqual([item.ok for item in failed], [False, True])
        self.assertEqual(attempted.count(primary.url), 1)

        attempted.clear()
        with patch("wmcollect.httpclient.time.sleep"):
            succeeded = Client(True).fetch(primary)
        self.assertEqual(len(succeeded), 1)
        self.assertTrue(succeeded[0].ok)
        self.assertNotIn(fallback.url, attempted)


if __name__ == "__main__":
    unittest.main()
