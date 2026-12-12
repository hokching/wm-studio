"""Optional FRED copy for the local stress and macro formulas.

Called only from the products module, and only when FRED_API_KEY is set.
The key stays in the query string required by FRED and is not written to disk.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request

from wmcollect.products.reference import MACRO_RULES, STRESS_SERIES
from wmcollect.products.store import Store


def pull_fred(store: Store, env: dict[str, str] | None = None) -> list[str]:
    source = env if env is not None else os.environ
    key = str(source.get("FRED_API_KEY", "")).strip()
    if not key:
        return []
    series_ids = [item["id"] for item in STRESS_SERIES]
    for _, series_id, _, _ in MACRO_RULES:
        if series_id not in series_ids:
            series_ids.append(series_id)
    copied = []
    for series_id in series_ids:
        query = urllib.parse.urlencode(
            {
                "series_id": series_id,
                "api_key": key,
                "file_type": "json",
                "sort_order": "desc",
                "limit": "24",
            }
        )
        url = "https://api.stlouisfed.org/fred/series/observations?" + query
        try:
            with urllib.request.urlopen(url, timeout=25) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError):
            continue
        wrote = False
        for observation in payload.get("observations") or []:
            raw = observation.get("value")
            if raw in {None, ".", ""}:
                continue
            try:
                value = float(raw)
            except (TypeError, ValueError):
                continue
            store.add_observation(series_id, str(observation.get("date") or ""), value, "FRED")
            wrote = True
        if wrote:
            copied.append(series_id)
    store.commit()
    return copied
