"""Chokepoint and route analogues from reference geography plus stored PortWatch counts."""

from __future__ import annotations

import json

from wmcollect.products.context import Context
from wmcollect.products.formulas import crude_loss_kbd, exposure_components, live_stress, war_risk_tier
from wmcollect.products.reference import BYPASSES, CHOKEPOINTS, EXPOSURE, chokepoint_by_id, country_name
from wmcollect.products.registry import handler
from wmcollect.products.result import ProductResult
from wmcollect.products.status import IMPLEMENTED, NOT_MEANINGFUL, PROXY

_EXPOSURE_METHOD = (
    "Structural exposure shares are this collector's qualitative shipping weights (0 to 1), not measured import shares. "
    "A component score is 100 * share * (0.35 + 0.65 * liveStress). "
    "liveStress is 0 when fewer than two PortWatch tanker-count days are stored for that chokepoint; "
    "otherwise it is the fractional drop of the latest tanker count from the mean of earlier days, clipped at 0. "
    "The vulnerability index is the sum of component scores, capped at 100. "
    "Oil-flow constants are rounded public EIA chokepoint volumes in kb/d. "
    "This is not a WorldMonitor exposure index."
)
_EMPTY_FUEL = (
    "Fuel-shortage rows in the upstream API are curated. "
    "This collector has no curated shortage table, and it does not infer confirmed shortages from headlines or from the unparsed EIA workbook."
)


def _tankers(ctx: Context) -> dict[str, list[tuple[str, float]]]:
    found = {}
    for item in CHOKEPOINTS:
        points = [(day, value) for day, value in ctx.store.observations(f"chokepoint:{item['id']}:tankers", item["id"]) if day <= ctx.day]
        points = _one_value_per_day(points)
        if points:
            found[item["id"]] = points
    return found


def _one_value_per_day(points: list[tuple[str, float]]) -> list[tuple[str, float]]:
    """Latest and history snapshots repeat the same PortWatch day under two sources.

    Agreeing copies are one day. Disagreeing copies are dropped rather than averaged.
    """
    grouped: dict[str, list[float]] = {}
    for day, value in points:
        grouped.setdefault(day, []).append(value)
    collapsed = []
    for day in sorted(grouped):
        values = grouped[day]
        if any(value != values[0] for value in values):
            continue
        collapsed.append((day, values[0]))
    return collapsed


def _profile(ctx: Context, iso2: str) -> dict:
    shares = EXPOSURE.get(iso2.upper(), {})
    report = exposure_components(shares, _tankers(ctx))
    report["iso2"] = iso2.upper()
    report["known"] = bool(shares)
    return report


def _inputs() -> list[str]:
    return ["GetChokepointStatus", "GetChokepointHistory"]


@handler("GetCountryChokepointIndex")
def country_index(ctx: Context, request: dict) -> ProductResult:
    iso2 = str(request.get("iso2") or request.get("country") or "").upper()
    profile = _profile(ctx, iso2)
    body = {
        "iso2": iso2,
        "hs2": request.get("hs2") or "",
        "fetchedAt": ctx.now,
        "exposures": profile["exposures"],
        "primaryChokepointId": profile["primaryChokepointId"],
        "vulnerabilityIndex": profile["vulnerabilityIndex"] if profile["known"] else None,
    }
    limitation = "HS2 is echoed and not applied; no trade-by-chapter table is stored."
    if not profile["known"]:
        limitation += f" {iso2 or 'blank'} is not in the reference exposure table, so no index was filled in."
    return ProductResult(
        "GetCountryChokepointIndex",
        PROXY,
        _EXPOSURE_METHOD,
        body,
        limitation,
        "no reference row" if not profile["known"] else f"{iso2} index {profile['vulnerabilityIndex']}",
        inputs=_inputs(),
    )


@handler("GetChokepointDependencies")
def dependencies(ctx: Context, request: dict) -> ProductResult:
    chokepoint_id = str(request.get("chokepointId") or request.get("chokepoint_id") or "").lower()
    meta = chokepoint_by_id(chokepoint_id)
    rows = []
    if meta:
        for iso2, shares in sorted(EXPOSURE.items()):
            share = shares.get(meta["id"])
            if not share:
                continue
            rows.append({"iso2": iso2, "country": country_name(iso2), "commodityId": "crude-petroleum", "share": share})
        rows.sort(key=lambda item: item["share"], reverse=True)
    return ProductResult(
        "GetChokepointDependencies",
        PROXY if meta else IMPLEMENTED,
        _EXPOSURE_METHOD + " The dependency list is the inverse of the exposure table for one chokepoint.",
        {
            "chokepointId": meta["id"] if meta else chokepoint_id,
            "chokepoint": meta["label"] if meta else "",
            "dependencies": rows,
            "generatedAt": ctx.now,
            "methodologyVersion": "local-exposure-1",
            "upstreamUnavailable": meta is None,
        },
        "" if meta else "Unknown chokepoint id.",
        f"{len(rows)} countries" if meta else "unknown chokepoint",
        inputs=_inputs(),
    )


@handler("ListVulnerabilityRankings")
def rankings(ctx: Context, request: dict) -> ProductResult:
    rows = []
    for iso2 in sorted(EXPOSURE):
        profile = _profile(ctx, iso2)
        rows.append(
            {
                "iso2": iso2,
                "country": country_name(iso2),
                "commodityId": "crude-petroleum",
                "vulnerabilityIndex": profile["vulnerabilityIndex"],
                "primaryChokepointId": profile["primaryChokepointId"],
                "band": war_risk_tier(profile["vulnerabilityIndex"]),
            }
        )
    rows.sort(key=lambda item: item["vulnerabilityIndex"], reverse=True)
    band = str(request.get("band") or "")
    if band:
        rows = [row for row in rows if row["band"] == band]
    limit = int(request.get("pageSize") or 30)
    return ProductResult(
        "ListVulnerabilityRankings",
        PROXY,
        _EXPOSURE_METHOD + " Countries are ranked by the vulnerability index.",
        {
            "generatedAt": ctx.now,
            "methodologyVersion": "local-exposure-1",
            "upstreamUnavailable": False,
            "vulnerabilities": rows[:limit],
        },
        "The ranking covers only countries in the reference table.",
        f"{min(len(rows), limit)} countries",
        inputs=_inputs(),
    )


@handler("GetCountryVulnerabilities")
def country_vulnerabilities(ctx: Context, request: dict) -> ProductResult:
    iso2 = str(request.get("iso2") or "").upper()
    profile = _profile(ctx, iso2)
    items = []
    if profile["known"]:
        items.append(
            {
                "commodityId": "crude-petroleum",
                "vulnerabilityIndex": profile["vulnerabilityIndex"],
                "evidence": profile["exposures"],
            }
        )
    return ProductResult(
        "GetCountryVulnerabilities",
        PROXY,
        _EXPOSURE_METHOD + " Only crude petroleum is scored, because that is the commodity the reference table describes.",
        {
            "iso2": iso2,
            "country": country_name(iso2),
            "generatedAt": ctx.now,
            "methodologyVersion": "local-exposure-1",
            "upstreamUnavailable": not profile["known"],
            "vulnerabilities": items,
        },
        "",
        "no reference row" if not profile["known"] else f"{iso2} crude {profile['vulnerabilityIndex']}",
        inputs=_inputs(),
    )


@handler("GetCountryCostShock")
def cost_shock(ctx: Context, request: dict) -> ProductResult:
    iso2 = str(request.get("iso2") or "").upper()
    chokepoint_id = str(request.get("chokepointId") or "").lower()
    meta = chokepoint_by_id(chokepoint_id)
    share = EXPOSURE.get(iso2, {}).get(meta["id"], 0) if meta else 0
    points = _tankers(ctx).get(meta["id"], []) if meta else []
    stress, ratio = live_stress(points)
    deficit = round(100 * share * stress, 2)
    profile = _profile(ctx, iso2)
    tier = war_risk_tier(profile["vulnerabilityIndex"] if profile["known"] else None)
    reason = ""
    if not meta:
        reason = "unknown chokepoint"
    elif iso2 not in EXPOSURE:
        reason = "country is not in the reference exposure table"
    return ProductResult(
        "GetCountryCostShock",
        PROXY,
        _EXPOSURE_METHOD
        + " supplyDeficitPct is 100 * exposureShare * liveStress, so it is 0 when tanker counts have not fallen. "
        "warRiskTier is the structural vulnerability band, not an insurance quote. "
        "warRiskPremiumBps is 10 * vulnerabilityIndex, a local unit, not a market premium.",
        {
            "iso2": iso2,
            "chokepointId": meta["id"] if meta else chokepoint_id,
            "hs2": request.get("hs2") or "",
            "fetchedAt": ctx.now,
            "hasEnergyModel": bool(meta and meta.get("oil_kbd")),
            "supplyDeficitPct": deficit,
            "coverageDays": None,
            "warRiskTier": tier,
            "warRiskPremiumBps": None if profile["vulnerabilityIndex"] is None else round(profile["vulnerabilityIndex"] * 10, 1),
            "liveFlowRatio": ratio,
            "unavailableReason": reason,
        },
        "HS2 is not applied. Coverage days are not estimated.",
        reason or f"deficit {deficit}% tier {tier}",
        inputs=_inputs(),
    )


@handler("GetMultiSectorCostShock")
def multi_sector(ctx: Context, request: dict) -> ProductResult:
    shock = cost_shock(ctx, request)
    deficit = shock.body.get("supplyDeficitPct") or 0
    sectors = [
        {"sector": "energy", "addedCostIndex": round(deficit * 1.0, 2), "unit": "local_index_not_currency"},
        {"sector": "food", "addedCostIndex": round(deficit * 0.4, 2), "unit": "local_index_not_currency"},
        {"sector": "manufactures", "addedCostIndex": round(deficit * 0.3, 2), "unit": "local_index_not_currency"},
    ]
    total = round(sum(item["addedCostIndex"] for item in sectors), 2)
    return ProductResult(
        "GetMultiSectorCostShock",
        PROXY,
        shock.method + " Sector indexes are deficit percent times 1.0, 0.4, and 0.3. They are not currency amounts.",
        {
            "iso2": shock.body.get("iso2"),
            "chokepointId": shock.body.get("chokepointId"),
            "closureDays": request.get("closureDays"),
            "fetchedAt": ctx.now,
            "sectors": sectors,
            "totalAddedCost": total,
            "warRiskTier": shock.body.get("warRiskTier"),
            "unavailableReason": shock.body.get("unavailableReason"),
        },
        "totalAddedCost is a local index, not dollars.",
        f"index {total}",
        inputs=_inputs(),
    )


@handler("GetBypassOptions")
def bypasses(ctx: Context, request: dict) -> ProductResult:
    chokepoint_id = str(request.get("chokepointId") or "").lower()
    meta = chokepoint_by_id(chokepoint_id)
    options = []
    if meta:
        for item in BYPASSES.get(meta["id"], ()):
            options.append(
                {
                    "id": item["id"],
                    "label": item["label"],
                    "extraTransitDays": item["extraDays"],
                    "waypointRisk": item["waypointRisk"],
                    "basis": "static geography in wmcollect.products.reference",
                }
            )
    return ProductResult(
        "GetBypassOptions",
        PROXY if meta else IMPLEMENTED,
        "Bypass corridors and extra days are static geography stored in this module. They are not a routed ocean network.",
        {
            "chokepointId": meta["id"] if meta else chokepoint_id,
            "cargoType": request.get("cargoType") or "",
            "closurePct": request.get("closurePct"),
            "fetchedAt": ctx.now,
            "options": options,
            "primaryChokepointWarRiskTier": "unknown",
        },
        "Cargo type does not change the static list.",
        f"{len(options)} options" if meta else "unknown chokepoint",
    )


@handler("RouteIntelligence")
def route_intelligence(ctx: Context, request: dict) -> ProductResult:
    return _route(ctx, request, "RouteIntelligence", include_geometry=False)


@handler("GetRouteExplorerLane")
def route_lane(ctx: Context, request: dict) -> ProductResult:
    return _route(ctx, request, "GetRouteExplorerLane", include_geometry=True)


def _route(ctx: Context, request: dict, operation_id: str, include_geometry: bool) -> ProductResult:
    origin = str(request.get("fromIso2") or "").upper()
    dest = str(request.get("toIso2") or "").upper()
    profile = _profile(ctx, dest)
    exposures = profile["exposures"]
    primary = profile["primaryChokepointId"]
    bypass = list(BYPASSES.get(primary, ())) if primary else []
    body = {
        "fromIso2": origin,
        "toIso2": dest,
        "hs2": request.get("hs2") or "",
        "cargoType": request.get("cargoType") or "",
        "fetchedAt": ctx.now,
        "primaryRouteId": f"local:{primary}" if primary else "",
        "chokepointExposures": exposures,
        "bypassOptions": [
            {"id": item["id"], "label": item["label"], "extraTransitDays": item["extraDays"], "waypointRisk": item["waypointRisk"]}
            for item in bypass
        ],
        "disruptionScore": profile["vulnerabilityIndex"] if profile["known"] else None,
        "warRiskTier": war_risk_tier(profile["vulnerabilityIndex"] if profile["known"] else None),
    }
    limitation = "The lane is the destination country's primary reference chokepoint, not a navigated path. HS2 is not applied. Freight rates are not parsed from the SCFI page."
    if include_geometry:
        body.update(
            {
                "primaryRouteGeometry": None,
                "estTransitDaysRange": _transit_range(primary),
                "estFreightUsdPerTeuRange": None,
                "noModeledLane": not profile["known"],
            }
        )
        limitation += " Geometry is not emitted."
    headline = "no reference exposure for destination" if not profile["known"] else f"{origin}->{dest} via {primary} score {profile['vulnerabilityIndex']}"
    return ProductResult(operation_id, PROXY, _EXPOSURE_METHOD + " " + limitation, body, limitation, headline, inputs=_inputs())


@handler("ComputeEnergyShockScenario")
def energy_shock(ctx: Context, request: dict) -> ProductResult:
    iso2 = str(request.get("country_code") or request.get("iso2") or request.get("countryCode") or "").upper()
    chokepoint_id = str(request.get("chokepoint_id") or request.get("chokepointId") or "").lower()
    try:
        disruption = float(request.get("disruption_pct") if request.get("disruption_pct") is not None else request.get("disruptionPct", 50))
    except (TypeError, ValueError):
        disruption = 50.0
    meta = chokepoint_by_id(chokepoint_id)
    share = EXPOSURE.get(iso2, {}).get(meta["id"], 0.0) if meta else 0.0
    loss = None if not meta else crude_loss_kbd(meta["id"], share, disruption)
    points = _tankers(ctx).get(meta["id"], []) if meta else []
    stress, ratio = live_stress(points)
    known = meta is not None and iso2 in EXPOSURE
    limitations = [
        "Crude loss uses the reference kb/d constant times the country's exposure share times the disruption percent.",
        "It is not a vessel-tracking balance.",
        "Gas volumes are not stored, so gas fields are empty rather than estimated.",
    ]
    if meta and not meta.get("oil_kbd"):
        limitations.append(meta.get("oil_note") or "No crude-loss constant is stored for this strait.")
    body = {
        "countryCode": iso2,
        "chokepointId": meta["id"] if meta else chokepoint_id,
        "disruptionPct": disruption,
        "dataAvailable": bool(known and loss is not None),
        "degraded": not points,
        "crudeLossKbd": loss,
        "gulfCrudeShare": share if meta and meta["id"] == "hormuz" else None,
        "liveFlowRatio": ratio,
        "portwatchCoverage": bool(points),
        "chokepointConfidence": "low" if not points else "medium",
        "coverageLevel": "reference_constant",
        "assessment": _assessment(iso2, meta, loss, disruption),
        "limitations": limitations,
        "currentFlows": {"basis": "reference constant", "crudeLossKbd": loss, "gulfCrudeShare": share},
        "preCrisisBaseline": {"basis": "same reference constant; not a measured baseline", "crudeLossKbd": loss},
        "gasImpact": {"dataAvailable": False, "assessment": "No gas series is stored."},
        "gasSensitivity": {"dataAvailable": False},
        "products": [],
        "reportedStocks": None,
        "reserveEstimate": None,
        "comtradeCoverage": False,
        "ieaStocksCoverage": False,
        "jodiOilCoverage": False,
        "effectiveCoverDays": None,
    }
    status = PROXY if body["dataAvailable"] or (meta and iso2 in EXPOSURE) else IMPLEMENTED
    headline = "insufficient reference" if loss is None else f"{iso2} {meta['id']} loss {loss} kb/d at {disruption}%"
    return ProductResult(
        "ComputeEnergyShockScenario",
        status,
        "Local petroleum-disruption arithmetic. "
        + " ".join(limitations),
        body,
        "Not a WorldMonitor energy model.",
        headline,
        inputs=_inputs(),
    )


@handler("GetChinaCorridorControlTowers")
def corridors(ctx: Context, request: dict) -> ProductResult:
    tankers = _tankers(ctx)
    payload = {"corridors": [], "note": "No single risk score is emitted."}
    for chokepoint_id in ("malacca", "taiwan", "suez", "hormuz"):
        meta = chokepoint_by_id(chokepoint_id)
        points = tankers.get(chokepoint_id, [])
        payload["corridors"].append(
            {
                "id": chokepoint_id,
                "label": meta["label"] if meta else chokepoint_id,
                "latestTankerCount": points[-1][1] if points else None,
                "latestDate": points[-1][0] if points else None,
                "provenance": "GetChokepointStatus preview" if points else "no PortWatch count in the stored sample",
                "unavailable": not points,
            }
        )
    unavailable = all(item["unavailable"] for item in payload["corridors"])
    counted = [
        f"{item['label']} {item['latestTankerCount']:g} on {item['latestDate']}"
        for item in payload["corridors"]
        if item["latestTankerCount"] is not None
    ]
    missing = [item["label"] for item in payload["corridors"] if item["latestTankerCount"] is None]
    if counted:
        headline = "; ".join(counted)
        if missing:
            headline += "; not in the stored preview: " + ", ".join(missing)
    else:
        headline = "no tanker counts in the stored preview"
    return ProductResult(
        "GetChinaCorridorControlTowers",
        IMPLEMENTED,
        "Lists Malacca, Taiwan Strait, Suez, and Hormuz with the latest stored PortWatch tanker count and the snapshot it came from. No composite corridor score is computed.",
        {"generatedAt": ctx.now, "payloadJson": json.dumps(payload), "upstreamUnavailable": unavailable},
        "Taiwan Strait had no count in the stored PortWatch preview unless a row mapped to it. Catalog vessel totals from the names layer are not daily tanker counts and are not substituted.",
        headline,
        inputs=_inputs(),
    )


@handler("ListEnergyDisruptions")
def energy_disruptions(ctx: Context, request: dict) -> ProductResult:
    events = []
    series = _tankers(ctx)
    for chokepoint_id, points in series.items():
        stress, ratio = live_stress(points)
        if stress < 0.5:
            continue
        meta = chokepoint_by_id(chokepoint_id)
        events.append(
            {
                "id": f"portwatch-drop-{chokepoint_id}-{points[-1][0]}",
                "assetType": "chokepoint",
                "assetId": chokepoint_id,
                "title": f"{meta['label'] if meta else chokepoint_id} tanker count is {round(stress * 100)}% below its earlier stored mean",
                "ongoing": True,
                "source": "portwatch_count_drop",
                "liveFlowRatio": ratio,
            }
        )
    return ProductResult(
        "ListEnergyDisruptions",
        IMPLEMENTED,
        "A disruption row is written only when a stored PortWatch tanker series falls at least 50% below the mean of its earlier points. Pipeline HTML pages are not turned into events.",
        {
            "classifierVersion": "local-portwatch-drop-1",
            "events": events,
            "fetchedAt": ctx.now,
            "upstreamUnavailable": False,
        },
        "",
        _disruption_headline(events, series),
        inputs=_inputs(),
    )


def _disruption_headline(events: list, series: dict) -> str:
    if events:
        return f"{len(events)} drops"
    if not series:
        return "0 drops; no stored tanker days"
    detail = ", ".join(
        f"{name} {len(points)} day" + ("s" if len(points) != 1 else "")
        for name, points in sorted(series.items())
    )
    return f"0 drops; {detail}"


@handler("ListFuelShortages")
def fuel_shortages(ctx: Context, request: dict) -> ProductResult:
    return ProductResult(
        "ListFuelShortages",
        NOT_MEANINGFUL,
        _EMPTY_FUEL,
        {"classifierVersion": "none", "fetchedAt": ctx.now, "shortages": [], "upstreamUnavailable": True},
        _EMPTY_FUEL,
        "no curated shortage rows",
    )


@handler("GetFuelShortageDetail")
def fuel_detail(ctx: Context, request: dict) -> ProductResult:
    return ProductResult(
        "GetFuelShortageDetail",
        NOT_MEANINGFUL,
        _EMPTY_FUEL,
        {"fetchedAt": ctx.now, "shortage": None, "unavailable": True},
        _EMPTY_FUEL,
        "no curated shortage rows",
    )


def _assessment(iso2: str, meta: dict | None, loss: float | None, disruption: float) -> str:
    if not meta:
        return "No chokepoint matched the reference table."
    if loss is None:
        return f"No crude-loss constant is stored for {meta['label']}."
    return (
        f"Local analogue: {loss} kb/d of the {meta['label']} reference flow, "
        f"times {iso2 or 'the country'}'s exposure share, at a {disruption}% disruption. "
        "Not a WorldMonitor assessment."
    )


def _transit_range(chokepoint_id: str) -> dict | None:
    ranges = {
        "malacca": {"minDays": 7, "maxDays": 14},
        "hormuz": {"minDays": 12, "maxDays": 20},
        "suez": {"minDays": 10, "maxDays": 18},
        "panama": {"minDays": 8, "maxDays": 16},
        "taiwan": {"minDays": 3, "maxDays": 8},
    }
    return ranges.get(chokepoint_id)
