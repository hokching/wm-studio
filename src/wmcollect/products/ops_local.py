"""Local account, batch, and inbox analogues. No outbound webhook delivery."""

from __future__ import annotations

import html
import json
import re
import secrets
from datetime import datetime, timezone

from wmcollect.products.context import Context
from wmcollect.products.registry import handler
from wmcollect.products.result import ProductResult
from wmcollect.products.status import IMPLEMENTED, NOT_MEANINGFUL, PROXY

_COMPANY_METHOD = (
    "Local SQLite watchlist in the products warehouse. "
    "WorldMonitor company monitoring is a disabled account product; this store is not that account. "
    "A material event is recorded only when a monitored company's name or CIK matches a filing parsed from the stored SEC current-filings sample. "
    "The stored fields used are the form, filer name, CIK, accession number, filing date, and item codes. "
    "Ellipsis-truncated SearchSecFilings fields are not searched. "
    "The default products run does not create companies."
)
_FILING_TITLE = re.compile(r"^(?P<form>\S+)\s+-\s+(?P<name>.+?)\s+\((?P<cik>\d+)\)")
_REFUSAL = "Turnstile is not bypassed, and this collector does not send email."


def _done(operation_id: str, status: str, method: str, body: dict, headline: str, limitation: str = "", inputs: list[str] | None = None) -> ProductResult:
    return ProductResult(operation_id, status, method, body, limitation, headline, inputs=inputs or [])


def _company(row) -> dict:
    return {
        "id": row["id"],
        "name": row["name"],
        "ticker": row["ticker"],
        "cik": row["cik"],
        "lifecycle": row["lifecycle"],
        "coverage": row["coverage"],
        "notes": row["notes"],
        "createdAt": row["created_at"],
        "updatedAt": row["updated_at"],
    }


def _generation(ctx: Context) -> str:
    return ctx.store.meta_get("company_generation", "0")


def _bump(ctx: Context) -> str:
    value = str(int(_generation(ctx) or "0") + 1)
    ctx.store.meta_set("company_generation", value)
    ctx.store.commit()
    return value


def _xml_text(chunk: str, tag: str) -> str:
    match = re.search(rf"<{tag}[^>]*>(.*?)</{tag}>", chunk, re.DOTALL)
    if not match:
        return ""
    return re.sub(r"\s+", " ", match.group(1)).strip()


def _material_filings(ctx: Context) -> list[dict]:
    """Parse 8-K entries that the stored atom sample still contains in full."""
    document = ctx.snapshots.get("ListMaterialEvents") or {}
    texts: list[str] = []
    for call in document.get("calls") or []:
        sample = call.get("sample") if isinstance(call, dict) else None
        if isinstance(sample, str) and "<entry>" in sample:
            texts.append(sample)
    filings = []
    for text in texts:
        for chunk in text.split("<entry>")[1:]:
            title = html.unescape(_xml_text(chunk, "title"))
            parsed = _FILING_TITLE.match(title)
            if not parsed:
                continue
            summary = html.unescape(_xml_text(chunk, "summary"))
            accession = ""
            for pattern in (r"AccNo:\s*</b>\s*([0-9-]+)", r"accession-number=([0-9-]+)"):
                found = re.search(pattern, summary) or re.search(pattern, chunk)
                if found:
                    accession = found.group(1)
                    break
            filed = ""
            filed_match = re.search(r"Filed:\s*</b>\s*(\d{4}-\d{2}-\d{2})", summary)
            if filed_match:
                filed = filed_match.group(1)
            elif _xml_text(chunk, "updated"):
                filed = _xml_text(chunk, "updated")[:10]
            filings.append(
                {
                    "source": "ListMaterialEvents",
                    "form": parsed.group("form"),
                    "name": parsed.group("name").strip(),
                    "cik": parsed.group("cik"),
                    "accession": accession,
                    "filed": filed,
                    "items": re.findall(r"Item\s+\d+(?:\.\d+)?", summary),
                    "title": title,
                }
            )
    return filings


def _digits(value: str) -> str:
    return re.sub(r"\D", "", value or "").lstrip("0")


def _company_matches_filing(company, filing: dict) -> bool:
    left = re.sub(r"\s+", " ", str(company["name"] or "").strip().lower())
    right = re.sub(r"\s+", " ", filing["name"].strip().lower())
    if len(left) >= 3 and (left == right or right.startswith(left + " ") or left.startswith(right + " ")):
        return True
    cik = _digits(str(company["cik"] or ""))
    if cik and cik == _digits(filing["cik"]):
        return True
    return False


def _matched_filings(ctx: Context, company) -> list[dict]:
    return [filing for filing in _material_filings(ctx) if _company_matches_filing(company, filing)]


def _set_coverage(ctx: Context, company, coverage: str) -> None:
    if company["coverage"] == coverage:
        return
    ctx.store.upsert_company(
        {
            "id": company["id"],
            "name": company["name"],
            "ticker": company["ticker"],
            "cik": company["cik"],
            "lifecycle": company["lifecycle"],
            "notes": company["notes"],
            "coverage": coverage,
            "created_at": company["created_at"],
            "updated_at": ctx.now,
        }
    )


def _join_filings(ctx: Context) -> None:
    """Attach parsed SEC filings to monitored companies. Nothing is added when the watchlist is empty."""
    for company in ctx.store.companies():
        matched = _matched_filings(ctx, company)
        _set_coverage(ctx, company, "partial" if matched else "none")
        for filing in matched:
            token = filing["accession"] or filing["title"]
            ctx.store.add_impact(
                {
                    "id": "imp_" + company["id"] + "_" + re.sub(r"[^A-Za-z0-9]+", "", token)[:40],
                    "company_id": company["id"],
                    "title": filing["title"],
                    "direction": "unknown",
                    "confidence": None,
                    "lifecycle": "open",
                    "evidence_json": json.dumps(
                        [
                            {
                                "source": filing["source"],
                                "form": filing["form"],
                                "name": filing["name"],
                                "cik": filing["cik"],
                                "accession": filing["accession"],
                                "filed": filing["filed"],
                                "items": filing["items"],
                            }
                        ]
                    ),
                    "created_at": ctx.now,
                }
            )
    ctx.store.commit()


@handler("ExecuteBatch")
def execute_batch(ctx: Context, request: dict, depth: int = 0) -> ProductResult:
    from wmcollect.products.registry import dispatch

    method = (
        "Runs up to 20 local analogue GET handlers in this process. "
        "It does not call WorldMonitor. Nested ExecuteBatch calls are rejected."
    )
    operations = request.get("operations") or request.get("calls") or []
    if not isinstance(operations, list):
        return _done("ExecuteBatch", IMPLEMENTED, method, {"failed": 1, "succeeded": 0, "results": []}, "operations must be a list")
    results = []
    failed = 0
    for item in operations[:20]:
        if not isinstance(item, dict):
            failed += 1
            results.append({"ok": False, "error": "operation must be an object"})
            continue
        name = item.get("operationId") or item.get("operation_id")
        if name == "ExecuteBatch" or depth > 0:
            failed += 1
            results.append({"operationId": name, "ok": False, "error": "nested batch is rejected"})
            continue
        outcome = dispatch(str(name), ctx, item.get("params") or item.get("request") or {}, depth=depth + 1)
        ok = outcome.status != "not_finished"
        if not ok:
            failed += 1
        results.append(
            {
                "operationId": name,
                "ok": ok,
                "reportStatus": outcome.phrase(),
                "body": outcome.body,
            }
        )
    succeeded = len(results) - failed
    extra = ""
    if len(operations) > 20:
        extra = f" {len(operations) - 20} operations were past the limit of 20 and were not run."
    return _done(
        "ExecuteBatch",
        IMPLEMENTED,
        method,
        {"failed": failed, "succeeded": succeeded, "results": results},
        f"{succeeded} succeeded, {failed} failed",
        extra.strip(),
    )


@handler("CreateMonitoredCompany")
def create_company(ctx: Context, request: dict) -> ProductResult:
    name = str(request.get("name") or "").strip()
    if not name:
        return _done(
            "CreateMonitoredCompany",
            IMPLEMENTED,
            _COMPANY_METHOD,
            {"company": None},
            "name is required; nothing was stored",
        )
    company_id = ctx.store.next_id("co")
    ctx.store.upsert_company(
        {
            "id": company_id,
            "name": name,
            "ticker": str(request.get("ticker") or "").upper(),
            "cik": str(request.get("cik") or ""),
            "lifecycle": "active",
            "notes": str(request.get("notes") or ""),
            "coverage": "none",
            "created_at": ctx.now,
            "updated_at": ctx.now,
        }
    )
    _bump(ctx)
    _join_filings(ctx)
    row = ctx.store.company(company_id)
    return _done("CreateMonitoredCompany", IMPLEMENTED, _COMPANY_METHOD, {"company": _company(row)}, f"created {company_id}")


@handler("UpdateMonitoredCompany")
def update_company(ctx: Context, request: dict) -> ProductResult:
    company_id = str(request.get("companyId") or request.get("id") or "")
    row = ctx.store.company(company_id)
    if row is None:
        return _done("UpdateMonitoredCompany", IMPLEMENTED, _COMPANY_METHOD, {"company": None}, "company not found")
    updated = {
        "id": row["id"],
        "name": str(request.get("name") or row["name"]),
        "ticker": str(request.get("ticker") or row["ticker"]).upper(),
        "cik": str(request.get("cik") or row["cik"]),
        "lifecycle": row["lifecycle"],
        "notes": str(request.get("notes") if request.get("notes") is not None else row["notes"]),
        "coverage": row["coverage"],
        "created_at": row["created_at"],
        "updated_at": ctx.now,
    }
    ctx.store.upsert_company(updated)
    _bump(ctx)
    _join_filings(ctx)
    return _done("UpdateMonitoredCompany", IMPLEMENTED, _COMPANY_METHOD, {"company": _company(ctx.store.company(company_id))}, f"updated {company_id}")


@handler("SetMonitoredCompanyState")
def set_state(ctx: Context, request: dict) -> ProductResult:
    company_id = str(request.get("companyId") or request.get("id") or "")
    lifecycle = str(request.get("lifecycle") or request.get("state") or "")
    row = ctx.store.company(company_id)
    if row is None or lifecycle not in {"active", "paused", "removed"}:
        return _done(
            "SetMonitoredCompanyState",
            IMPLEMENTED,
            _COMPANY_METHOD,
            {"company": None, "snapshotRequired": False},
            "company id and lifecycle active|paused|removed are required",
        )
    ctx.store.upsert_company(
        {
            "id": row["id"],
            "name": row["name"],
            "ticker": row["ticker"],
            "cik": row["cik"],
            "lifecycle": lifecycle,
            "notes": row["notes"],
            "coverage": row["coverage"],
            "created_at": row["created_at"],
            "updated_at": ctx.now,
        }
    )
    _bump(ctx)
    return _done(
        "SetMonitoredCompanyState",
        IMPLEMENTED,
        _COMPANY_METHOD,
        {"company": _company(ctx.store.company(company_id)), "snapshotRequired": False},
        f"{company_id} -> {lifecycle}",
    )


@handler("ImportMonitoredCompanyBatch")
def import_companies(ctx: Context, request: dict) -> ProductResult:
    rows = request.get("companies") or request.get("rows") or []
    results = []
    created = rejected = 0
    if not isinstance(rows, list):
        rows = []
    for item in rows[:100]:
        name = str((item or {}).get("name") or "").strip() if isinstance(item, dict) else ""
        if not name:
            rejected += 1
            results.append({"ok": False, "reason": "name required"})
            continue
        created_result = create_company(ctx, item)
        created += 1
        results.append({"ok": True, "companyId": created_result.body["company"]["id"]})
    return _done(
        "ImportMonitoredCompanyBatch",
        IMPLEMENTED,
        _COMPANY_METHOD + " At most 100 rows are accepted.",
        {"createdCount": created, "rejectedCount": rejected, "replayedCount": 0, "results": results},
        f"created {created}, rejected {rejected}",
    )


@handler("ListMonitoredCompanies")
def list_companies(ctx: Context, request: dict) -> ProductResult:
    _join_filings(ctx)
    lifecycle = str(request.get("lifecycle") or "")
    rows = [_company(row) for row in ctx.store.companies(lifecycle)]
    return _done(
        "ListMonitoredCompanies",
        IMPLEMENTED,
        _COMPANY_METHOD,
        {"companies": rows, "nextCursor": "", "snapshot": {"generation": _generation(ctx)}},
        f"{len(rows)} companies",
    )


@handler("GetCompanyCoverage")
def company_coverage(ctx: Context, request: dict) -> ProductResult:
    _join_filings(ctx)
    company_id = str(request.get("company_id") or request.get("companyId") or "")
    row = ctx.store.company(company_id)
    if row is None:
        return _done("GetCompanyCoverage", IMPLEMENTED, _COMPANY_METHOD, {"companyId": company_id, "coverage": None}, "company not found")
    sources = sorted({filing["source"] for filing in _matched_filings(ctx, row)})
    return _done(
        "GetCompanyCoverage",
        IMPLEMENTED,
        _COMPANY_METHOD,
        {"companyId": company_id, "coverage": {"state": row["coverage"], "sources": sources}},
        row["coverage"],
    )


@handler("GetCompanyMaterialEvent")
def material_event(ctx: Context, request: dict) -> ProductResult:
    _join_filings(ctx)
    impact_id = str(request.get("impact_id") or request.get("impactId") or "")
    row = ctx.store.impact(impact_id)
    if row is None:
        return _done(
            "GetCompanyMaterialEvent",
            IMPLEMENTED,
            _COMPANY_METHOD,
            {"event": None, "evidence": [], "evidenceTotalCount": 0, "evidenceTruncated": False, "impact": None},
            "impact not found",
        )
    evidence = json.loads(row["evidence_json"])
    return _done(
        "GetCompanyMaterialEvent",
        IMPLEMENTED,
        _COMPANY_METHOD,
        {
            "event": {"id": row["id"], "title": row["title"], "companyId": row["company_id"]},
            "impact": {"id": row["id"], "direction": row["direction"], "confidence": row["confidence"], "lifecycle": row["lifecycle"]},
            "evidence": evidence,
            "evidenceTotalCount": len(evidence),
            "evidenceTruncated": False,
        },
        row["title"],
    )


@handler("ListCompanyEventImpacts")
def list_impacts(ctx: Context, request: dict) -> ProductResult:
    _join_filings(ctx)
    company_id = str(request.get("company_id") or request.get("companyId") or "")
    rows = []
    for row in ctx.store.impacts(company_id):
        rows.append(
            {
                "id": row["id"],
                "companyId": row["company_id"],
                "title": row["title"],
                "direction": row["direction"],
                "confidence": row["confidence"],
                "lifecycle": row["lifecycle"],
                "createdAt": row["created_at"],
            }
        )
    return _done(
        "ListCompanyEventImpacts",
        IMPLEMENTED,
        _COMPANY_METHOD,
        {"impacts": rows, "nextCursor": "", "snapshot": {"generation": _generation(ctx)}},
        f"{len(rows)} impacts",
    )


@handler("ListCompanyEventChanges")
def list_changes(ctx: Context, request: dict) -> ProductResult:
    try:
        cursor = int(request.get("cursor") or 0)
    except (TypeError, ValueError):
        cursor = 0
    changes = ctx.store.changes_after(cursor)
    impacts = []
    last = cursor
    for change in changes:
        impact = ctx.store.impact(change["impact_id"])
        last = change["id"]
        if impact:
            impacts.append({"cursor": change["id"], "impactId": impact["id"], "title": impact["title"], "createdAt": change["created_at"]})
    return _done(
        "ListCompanyEventChanges",
        IMPLEMENTED,
        _COMPANY_METHOD + " The cursor is a local integer, not a signed WorldMonitor cursor.",
        {"impacts": impacts, "nextCursor": str(last), "pollState": "local"},
        f"{len(impacts)} changes",
    )


@handler("GetCompanyMonitoringStatus")
def monitoring_status(ctx: Context, request: dict) -> ProductResult:
    count = len(ctx.store.companies())
    return _done(
        "GetCompanyMonitoringStatus",
        IMPLEMENTED,
        _COMPANY_METHOD + " Feature flags say the upstream product is disabled and this local store is on.",
        {
            "accessState": "local",
            "companyCount": count,
            "companyLimit": 100,
            "featureFlags": {"localStore": True, "worldmonitorAccount": False, "upstreamDisabled": True},
            "snapshotGeneration": _generation(ctx),
        },
        f"{count} companies, limit 100",
    )


@handler("GetConsumerPriceFreshness")
def price_freshness(ctx: Context, request: dict) -> ProductResult:
    method = (
        "Freshness of the FAO Food Price Index snapshot this collector already stored. "
        "Retailer scrape success is not available because this collector does not scrape retailers. "
        "A feed is stalled when the snapshot is older than 45 days."
    )
    document = ctx.snapshots.get("GetConsumerPriceOverview") or {}
    retrieved = str(document.get("retrieved_at") or "")
    parsed = ctx.store.latest_value("fao:ffpi") is not None
    age = _age_minutes(ctx.now, retrieved)
    stalled = age is None or age > 45 * 24 * 60
    return _done(
        "GetConsumerPriceFreshness",
        PROXY,
        method,
        {
            "asOf": retrieved,
            "marketCode": str(request.get("market_code") or "FAO"),
            "overallFreshnessMin": age,
            "retailers": [
                {
                    "name": "FAO Food Price Index",
                    "lastRun": retrieved,
                    "parseSuccess": parsed,
                    "stalled": stalled,
                    "note": "Not a retailer feed.",
                }
            ],
            "stalledCount": 1 if stalled else 0,
            "upstreamUnavailable": not bool(document),
        },
        "FAO snapshot" if document else "no consumer-price snapshot",
        inputs=["GetConsumerPriceOverview"] if document else [],
    )


@handler("SubmitReport")
def submit_report(ctx: Context, request: dict) -> ProductResult:
    message = str(request.get("message") or "").strip()
    method = "Stores one feedback report in the local warehouse. It is not sent to WorldMonitor and it is not acted on."
    if not message:
        return _done("SubmitReport", IMPLEMENTED, method, {"advisoryUrl": "", "notice": "message is required", "reportId": "", "status": "rejected"}, "message required")
    report_id = ctx.store.next_id("rpt")
    ctx.store.add_feedback(
        {"id": report_id, "payload_json": json.dumps({"message": message, "category": request.get("category") or ""}), "status": "stored_locally", "created_at": ctx.now}
    )
    ctx.store.commit()
    return _done(
        "SubmitReport",
        IMPLEMENTED,
        method,
        {"advisoryUrl": "", "notice": "Stored only on this machine.", "reportId": report_id, "status": "stored_locally"},
        report_id,
    )


@handler("GetGivingSummary")
def giving(ctx: Context, request: dict) -> ProductResult:
    return _done(
        "GetGivingSummary",
        NOT_MEANINGFUL,
        "WorldMonitor's giving summary is that product's own donation projections. This collector stores no donation ledger and does not invent flows.",
        {"dataAvailable": False, "fetchedAt": "0", "summary": None},
        "no local donation ledger",
    )


@handler("GetBootstrapData")
def bootstrap(ctx: Context, request: dict) -> ProductResult:
    method = (
        "Bundles short JSON summaries of collector snapshots. "
        "Fast tier returns at most 20 keys. This is not a WorldMonitor dashboard cache, and no dashboard is served."
    )
    keys = [str(item) for item in request.get("keys") or []]
    tier = str(request.get("tier") or "fast")
    available = []
    for operation_id, document in sorted(ctx.snapshots.items()):
        summary = {
            "status": document.get("status"),
            "retrievedAt": document.get("retrieved_at"),
            "contentKind": document.get("content_kind"),
        }
        available.append((operation_id, json.dumps(summary)))
    if not keys:
        chosen = available if tier == "slow" else available[:20]
        missing = []
    else:
        lookup = dict(available)
        chosen = [(key, lookup[key]) for key in keys if key in lookup]
        missing = [key for key in keys if key not in lookup]
    return _done(
        "GetBootstrapData",
        IMPLEMENTED,
        method,
        {"data": {key: value for key, value in chosen}, "missing": missing},
        f"{len(chosen)} keys, {len(missing)} missing",
    )


@handler("RecordBaselineSnapshot")
def record_baseline(ctx: Context, request: dict) -> ProductResult:
    return _done(
        "RecordBaselineSnapshot",
        NOT_MEANINGFUL,
        "The upstream operation is deprecated and rejects client-supplied counts. This module also rejects them. Baselines are written only while reading stored snapshots.",
        {"error": "disabled: client-supplied baseline counts are rejected", "updated": False},
        "rejected client baseline write",
    )


@handler("ListXFeed")
def x_feed(ctx: Context, request: dict) -> ProductResult:
    return _done(
        "ListXFeed",
        NOT_MEANINGFUL,
        "The official X API is paid. This collector does not scrape X and does not return posts.",
        {"count": 0, "enabled": False, "error": "X is not scraped and the paid X API is not called.", "posts": []},
        "X is not scraped",
    )


@handler("RegisterInterest")
def register_interest(ctx: Context, request: dict) -> ProductResult:
    return _done(
        "RegisterInterest",
        NOT_MEANINGFUL,
        "The upstream form is Turnstile-gated and sends mail. " + _REFUSAL + " The email is not stored.",
        {"emailSuppressed": True, "position": 0, "referralCode": "", "referralCount": 0, "status": "refused"},
        "refused; Turnstile not bypassed",
    )


@handler("SubmitContact")
def submit_contact(ctx: Context, request: dict) -> ProductResult:
    return _done(
        "SubmitContact",
        NOT_MEANINGFUL,
        "The upstream contact form is Turnstile-gated and emails operators. " + _REFUSAL + " The message is not stored.",
        {"emailSent": False, "status": "refused"},
        "refused; Turnstile not bypassed",
    )


@handler("GetWingbitsStatus")
def wingbits(ctx: Context, request: dict) -> ProductResult:
    return _done(
        "GetWingbitsStatus",
        IMPLEMENTED,
        "Reports whether this collector is configured to call Wingbits. It is not. Live flight samples, when the fetch path succeeds, come from adsb.lol.",
        {"configured": False},
        "Wingbits is not configured",
    )


@handler("SubmitErrorReport")
def submit_error(ctx: Context, request: dict) -> ProductResult:
    method = "Stores a reader's correction in the local warehouse. Nothing is sent upstream."
    if str(request.get("website") or "").strip():
        return _done("SubmitErrorReport", IMPLEMENTED, method, {"reportId": "", "status": "rejected"}, "honeypot website field was set")
    message = str(request.get("message") or "").strip()
    if not message:
        return _done("SubmitErrorReport", IMPLEMENTED, method, {"reportId": "", "status": "rejected"}, "message required")
    report_id = ctx.store.next_id("err")
    ctx.store.add_error_report(
        {
            "id": report_id,
            "story_id": str(request.get("storyId") or ""),
            "url": str(request.get("url") or ""),
            "message": message,
            "contact": str(request.get("contact") or ""),
            "status": "open",
            "public_note": "",
            "created_at": ctx.now,
            "reviewed_at": "",
        }
    )
    ctx.store.commit()
    return _done("SubmitErrorReport", IMPLEMENTED, method, {"reportId": report_id, "status": "stored_locally"}, report_id)


@handler("ListErrorReports")
def list_errors(ctx: Context, request: dict) -> ProductResult:
    status = str(request.get("status") or "")
    reports = [_error(row) for row in ctx.store.error_reports(status)]
    return _done(
        "ListErrorReports",
        IMPLEMENTED,
        "Reads locally stored reader corrections.",
        {"reports": reports, "state": "local"},
        f"{len(reports)} reports",
    )


@handler("ReviewErrorReport")
def review_error(ctx: Context, request: dict) -> ProductResult:
    report_id = str(request.get("reportId") or "")
    decision = str(request.get("decision") or "")
    row = ctx.store.error_report(report_id)
    if row is None or decision not in {"accept", "reject"}:
        return _done(
            "ReviewErrorReport",
            IMPLEMENTED,
            "Accepts or rejects a local error report.",
            {"report": None},
            "reportId and decision accept|reject are required",
        )
    status = "accepted" if decision == "accept" else "rejected"
    ctx.store.update_error_report(report_id, status, str(request.get("publicNote") or ""), ctx.now)
    ctx.store.commit()
    return _done("ReviewErrorReport", IMPLEMENTED, "Accepts or rejects a local error report.", {"report": _error(ctx.store.error_report(report_id))}, status)


@handler("ListLabelChanges")
def label_changes(ctx: Context, request: dict) -> ProductResult:
    changes = []
    for row in ctx.store.label_changes():
        changes.append(
            {
                "at": row["changed_at"],
                "field": "corroboration",
                "next": row["next"],
                "previous": row["previous"],
                "nextPublishers": json.loads(row["next_publishers"]),
                "previousPublishers": json.loads(row["previous_publishers"]),
                "reason": "publisher set changed between product runs",
                "storyId": row["title_key"],
                "title": row["title"],
                "link": row["url"],
                "sources": json.loads(row["next_publishers"]),
            }
        )
    counts = ctx.store.label_counts()
    return _done(
        "ListLabelChanges",
        IMPLEMENTED,
        "A story is corroborated when stored articles with the same normalized title come from two or more domains, otherwise singlePublisher. Changes are diffs against the previous products run.",
        {
            "changes": changes,
            "counts": {
                "at": ctx.now,
                "corroborated": counts.get("corroborated", 0),
                "singlePublisher": counts.get("singlePublisher", 0),
                "stories": sum(counts.values()),
                "tier4Only": 0,
                "unknown": counts.get("unknown", 0),
            },
            "retentionDays": 0,
            "state": "local",
        },
        f"{len(changes)} changes, {sum(counts.values())} stories",
        inputs=["ListNewsPool", "SearchGdeltDocuments", "SearchHeadlines"],
    )


@handler("ListSentAlerts")
def sent_alerts(ctx: Context, request: dict) -> ProductResult:
    alerts = [
        {"title": row["title"], "link": row["link"], "sentAt": row["sent_at"], "source": row["source"]}
        for row in ctx.store.alerts()
    ]
    return _done(
        "ListSentAlerts",
        IMPLEMENTED,
        "Lists alerts this module wrote when a stored GPS or earthquake series crossed its own threshold. Nothing is pushed to an account.",
        {"alerts": alerts, "state": "local"},
        f"{len(alerts)} alerts",
    )


@handler("ListWebhooks")
def list_webhooks(ctx: Context, request: dict) -> ProductResult:
    rows = [
        {"subscriberId": row["id"], "callbackUrl": row["callback_url"], "eventType": row["event_type"], "createdAt": row["created_at"]}
        for row in ctx.store.webhooks()
    ]
    return _done(
        "ListWebhooks",
        IMPLEMENTED,
        "Lists locally registered callback URLs. The secret is omitted. This module does not POST to callback URLs.",
        {"webhooks": rows},
        f"{len(rows)} webhooks; delivery disabled",
    )


@handler("RegisterWebhook")
def register_webhook(ctx: Context, request: dict) -> ProductResult:
    url = str(request.get("callbackUrl") or request.get("url") or "").strip()
    event_type = str(request.get("eventType") or request.get("event_type") or "").strip()
    method = "Stores a callback URL and a one-time secret locally. No HTTP request is made to the callback."
    if not url or not event_type:
        return _done("RegisterWebhook", IMPLEMENTED, method, {"secret": "", "subscriberId": ""}, "callbackUrl and eventType are required")
    subscriber_id = ctx.store.next_id("wh")
    secret = secrets.token_hex(16)
    ctx.store.add_webhook({"id": subscriber_id, "callback_url": url, "event_type": event_type, "secret": secret, "created_at": ctx.now})
    ctx.store.commit()
    return _done("RegisterWebhook", IMPLEMENTED, method, {"secret": secret, "subscriberId": subscriber_id}, subscriber_id)


def _error(row) -> dict:
    return {
        "id": row["id"],
        "storyId": row["story_id"],
        "url": row["url"],
        "message": row["message"],
        "contact": row["contact"],
        "status": row["status"],
        "publicNote": row["public_note"],
        "createdAt": row["created_at"],
        "reviewedAt": row["reviewed_at"],
    }


def _age_minutes(now: str, retrieved: str) -> float | None:
    if not retrieved:
        return None
    try:
        left = datetime.fromisoformat(now.replace("Z", "+00:00"))
        right = datetime.fromisoformat(retrieved.replace("Z", "+00:00"))
    except ValueError:
        return None
    if left.tzinfo is None:
        left = left.replace(tzinfo=timezone.utc)
    if right.tzinfo is None:
        right = right.replace(tzinfo=timezone.utc)
    return round((left - right).total_seconds() / 60, 1)
