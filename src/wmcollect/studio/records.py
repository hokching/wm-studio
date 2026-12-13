"""Wrap stored collector snapshots and products-module envelopes for the studio."""

from __future__ import annotations

COLLECTOR_NOTES = {
    "fetched": "A public source responded and the sample is stored below. WorldMonitor was not called.",
    "implemented_needs_key": "The collector client exists and was not called because a key is missing. No key was created.",
    "blocked_by_terms": "The collector did not call this source. The terms do not allow it.",
    "not_implementable": "The collector fetch path records this operation and does not run it. The products module is the separate path.",
    "fetch_failed": "The collector attempted the fetch and it did not succeed. Nothing was filled in.",
}

PRODUCT_NOTES = {
    "implemented": "The local handler ran. This does not mean the body is a successful WorldMonitor product.",
    "implemented as proxy": "The local handler ran using a proxy input. This is not a WorldMonitor product.",
    "implemented but needs an AI key/config": "The handler is implemented and did not call a model, because no AI provider, model, and key are configured.",
    "implemented but needs a data key": "The handler is implemented and a data key is missing. No key was created.",
    "not meaningfully implementable": "The products module refused this operation. Turnstile, paid feeds, and account plumbing are not bypassed.",
    "not finished": "The products module did not finish this operation.",
}


def collector_note(status: str) -> str:
    return COLLECTOR_NOTES.get(status, "Stored result from the collector fetch path.")


def product_note(status: str) -> str:
    return PRODUCT_NOTES.get(status, "Stored result from the local products module. This is not a WorldMonitor product.")


def present_collector(document: dict) -> dict:
    calls = document.get("calls") or []
    errors = [str(call.get("error")) for call in calls if call.get("error")]
    return {
        "operation_id": document.get("worldmonitor_operation_id") or document.get("operation_id") or "",
        "result_kind": "collector",
        "status": document.get("status") or "",
        "status_note": collector_note(document.get("status") or ""),
        "retrieved_at": document.get("retrieved_at") or "",
        "http_statuses": [call.get("status") for call in calls],
        "source_name": document.get("source_name") or "",
        "error": "; ".join(errors),
        "detail": document.get("detail") or "",
        "missing_keys": list(document.get("missing_keys") or []),
        "body": document,
    }


def present_product(document: dict) -> dict:
    status = document.get("report_status") or document.get("status") or ""
    return {
        "operation_id": document.get("operation_id") or "",
        "result_kind": "products",
        "status": status,
        "status_note": product_note(status),
        "retrieved_at": document.get("generated_at") or "",
        "http_statuses": [],
        "source_name": "wmcollect.products",
        "error": "",
        "detail": document.get("limitation") or document.get("method") or "",
        "missing_keys": [],
        "body": document,
    }


def present_document(document: dict, *, kind: str) -> dict:
    if kind == "products" or document.get("local_analogue") is True:
        return present_product(document)
    return present_collector(document)


def summary(record: dict) -> dict:
    return {key: value for key, value in record.items() if key != "body"}
