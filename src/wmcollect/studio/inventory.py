"""The 270 operations, which path runs each one, and the status already on disk."""

from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import urlparse

from wmcollect.studio.records import collector_note, product_note
from wmcollect.studio.windows import HOST_WINDOWS, SPECIAL_WINDOWS


def build_inventory(
    root: Path,
    plans: list,
    *,
    latest_records: dict[str, tuple[str, dict]] | None = None,
    latest_collector_run_id: str = "",
    latest_collector_at: str = "",
    products_run_id: str = "",
) -> dict:
    coverage = json.loads((root / "coverage" / "coverage.json").read_text(encoding="utf-8"))
    by_coverage = {row["operation_id"]: row for row in coverage.get("operations") or []}
    products: dict[str, dict] = {}
    product_dir = root / "coverage" / "products"
    if product_dir.is_dir():
        for path in product_dir.glob("*.json"):
            document = json.loads(path.read_text(encoding="utf-8"))
            operation_id = document.get("operation_id") or path.stem
            products[operation_id] = document
    index_path = root / "catalog" / "openapi-operation-index.json"
    summaries: dict[str, str] = {}
    extra_ids: list[str] = []
    if index_path.is_file():
        index = json.loads(index_path.read_text(encoding="utf-8"))
        summaries = {item.get("operation_id", ""): item.get("summary") or "" for item in index.get("operations") or []}
        known = {plan.row.operation_id for plan in plans}
        extra_ids = sorted(operation_id for operation_id in summaries if operation_id and operation_id not in known)

    latest_map = latest_records or {}
    operations = [
        _operation(
            plan,
            by_coverage.get(plan.row.operation_id, {}),
            products.get(plan.row.operation_id),
            latest_map.get(plan.row.operation_id),
            products_run_id=products_run_id,
        )
        for plan in plans
    ]
    collector_count = sum(1 for item in operations if item["run_path"] == "collector")
    products_count = sum(1 for item in operations if item["run_path"] == "products")
    live_counts: dict[str, int] = {}
    for item in operations:
        st = item["collector_status"]
        live_counts[st] = live_counts.get(st, 0) + 1
    return {
        "count": len(operations),
        "collector_count": collector_count,
        "products_count": products_count,
        "worldmonitor_called": False,
        "coverage_generated_at": latest_collector_at or coverage.get("generated_at") or "",
        "coverage_counts": live_counts if latest_map else (coverage.get("counts") or {}),
        "latest_collector_run_id": latest_collector_run_id,
        "products_generated_at": _one_time(products),
        "openapi_index_count": len(summaries),
        "openapi_ids_not_in_catalog": extra_ids,
        "operations": operations,
    }


def _operation(
    plan,
    coverage: dict,
    product: dict | None,
    latest: tuple[str, dict] | None = None,
    *,
    products_run_id: str = "",
) -> dict:
    row = plan.row
    run_path = "products" if plan.disposition == "not_implementable" else "collector"
    hosts = []
    for call in plan.calls:
        host = urlparse(call.url).netloc
        if host and host not in hosts:
            hosts.append(host)
    window_hosts = []
    for host in hosts:
        window = HOST_WINDOWS.get(host)
        if window is not None:
            window_hosts.append({"host": host, "source": window.source, "window": window.stated or f"{window.enforced_seconds:g}s spacing"})
        elif host in SPECIAL_WINDOWS:
            window_hosts.append({"host": host, "source": SPECIAL_WINDOWS[host]["source"], "window": SPECIAL_WINDOWS[host]["window"]})
    products_status = ""
    if product is not None:
        products_status = product.get("report_status") or ""

    latest_run_id = ""
    latest_rec: dict | None = None
    if latest is not None:
        latest_run_id, latest_rec = latest

    if run_path == "collector" and latest_rec is not None:
        collector_status = str(latest_rec.get("status") or coverage.get("status") or plan.disposition)
        status_note = str(latest_rec.get("status_note") or collector_note(collector_status))
        if collector_status in {"fetched", "fetch_failed"}:
            missing = []
        else:
            missing = list(latest_rec.get("missing_keys") or plan.missing_keys)
        detail = str(latest_rec.get("detail") or coverage.get("detail") or plan.detail or "")
        error = str(latest_rec.get("error") or "")
        last_retrieved_at = str(latest_rec.get("retrieved_at") or coverage.get("retrieved_at") or "")
        http_vals = [str(s) for s in (latest_rec.get("http_statuses") or []) if s is not None]
        last_http_status = " ".join(http_vals)
    else:
        collector_status = coverage.get("status") or plan.disposition
        if run_path == "products":
            status_note = product_note(products_status) if products_status else collector_note("not_implementable")
            if product is not None and products_run_id:
                latest_run_id = products_run_id
        else:
            status_note = collector_note(collector_status)
        missing = list(plan.missing_keys)
        if not missing and coverage.get("env_vars"):
            missing = str(coverage.get("env_vars")).split()
        detail = coverage.get("detail") or plan.detail or ""
        error = coverage.get("error") or ""
        last_retrieved_at = (product or {}).get("generated_at") if run_path == "products" else (coverage.get("retrieved_at") or "")
        last_http_status = coverage.get("http_status") or ""

    return {
        "operation_id": row.operation_id,
        "service": row.service,
        "method": row.method,
        "path": row.path,
        "what_it_does": row.what_it_does,
        "alternative_name": row.alternative_name,
        "alternative_url": row.alternative_url,
        "access": row.access,
        "fit": row.fit,
        "license_or_terms": row.license_or_terms,
        "run_path": run_path,
        "disposition": plan.disposition,
        "collector_status": collector_status,
        "products_status": products_status or None,
        "status_note": status_note,
        "missing_keys": missing,
        "signup_url": plan.signup_url or coverage.get("signup_url") or "",
        "detail": detail,
        "error": error,
        "content_kind": coverage.get("content_kind") or "",
        "last_retrieved_at": last_retrieved_at,
        "last_http_status": last_http_status,
        "latest_run_id": latest_run_id,
        "has_stored_data": bool(latest_run_id),
        "hosts": hosts,
        "window_hosts": window_hosts,
    }


def _one_time(products: dict[str, dict]) -> str:
    times = sorted({str(document.get("generated_at") or "") for document in products.values() if document.get("generated_at")})
    return times[-1] if times else ""
