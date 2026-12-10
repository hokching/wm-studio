"""Turn each catalog row into a plan. Product scores are not invented."""

from __future__ import annotations

import os
import re
from collections.abc import Mapping

from wmcollect.endpoints import component_calls, open_calls
from wmcollect.keyed import key_specs
from wmcollect.models import CatalogRow, Plan

BLOCKED = {
    "ListAcledEvents": (
        "ACLED's Open tier does not include API access. Access is granted by organization. "
        "The API is not called and the site is not scraped."
    ),
    "ListIranEvents": (
        "LiveUAMap is not an open API and is not scraped. The ACLED substitute named in the map "
        "has the same organization-gated terms."
    ),
    "ListUnrestEvents": (
        "The verified layer is ACLED, which is organization-gated, so this operation is not called. "
        "GDELT is not used as a way around that restriction. GDELT documents are collected on their own "
        "under SearchGdeltDocuments."
    ),
    "GetDefenseIndustrialBase": (
        "SIPRI arms-transfer files are available only after accepting SIPRI terms. "
        "There is no unauthenticated programmatic API, and the click-wrap download is not automated."
    ),
}

_URL_RE = re.compile(r"https?://[^\s)\]>,'\"]+")


def build_plans(rows: list[CatalogRow], env: Mapping[str, str] | None = None) -> list[Plan]:
    environment = env if env is not None else os.environ
    opens = open_calls()
    components = component_calls()
    keyed = key_specs()
    return [build_plan(row, environment, opens, components, keyed) for row in rows]


def build_plan(row, env, opens, components, keyed) -> Plan:
    if row.operation_id in BLOCKED:
        return Plan(
            row=row,
            disposition="blocked_by_terms",
            detail=BLOCKED[row.operation_id],
            proxy_links=_proxies(row),
        )
    if not row.usable:
        detail = (
            "No public equivalent of this WorldMonitor function. "
            "Named inputs are linked as proxies and are not a reconstruction of the product."
        )
        if row.operation_id == "ListXFeed":
            detail += " The official X API is paid. There is no free official feed, and X is not scraped."
        if row.operation_id == "GetMarketBreadthHistory":
            detail += " Official S&P 500 constituent breadth is licensed and is not approximated with a substitute index."
        if row.operation_id in {"GetFearGreedIndex", "GetEconomicStress", "GetMacroSignals"}:
            detail += " The composite score is not computed."
        return Plan(
            row=row,
            disposition="not_implementable",
            detail=detail,
            proxy_links=_proxies(row),
        )
    calls = list(opens.get(row.operation_id, []))
    calls.extend(components.get(row.operation_id, []))
    spec = keyed.get(row.operation_id)
    missing: list[str] = []
    signup = ""
    signup_note = ""
    if spec:
        signup = spec.signup_url
        signup_note = spec.signup_note
        if spec.satisfied(env):
            calls.extend(spec.build(env))
        else:
            missing = spec.preferred_env()
    if spec and missing and not calls:
        return Plan(
            row=row,
            disposition="needs_key",
            env_vars=missing,
            signup_url=signup,
            signup_note=signup_note,
            missing_keys=missing,
            detail=signup_note,
        )
    if not calls:
        return Plan(
            row=row,
            disposition="fetch",
            detail="No fetcher was registered for this usable operation.",
        )
    detail = signup_note if missing else ""
    return Plan(
        row=row,
        disposition="fetch",
        calls=calls,
        env_vars=missing,
        signup_url=signup,
        signup_note=signup_note,
        missing_keys=missing,
        detail=detail,
    )


def _proxies(row: CatalogRow) -> list[dict[str, str]]:
    found: list[str] = []
    for match in _URL_RE.findall(f"{row.notes} {row.alternative_url}"):
        url = match.rstrip(".,;")
        if "worldmonitor" in url.lower():
            continue
        if url not in found:
            found.append(url)
    return [{"label": "proxy", "url": url} for url in found]
