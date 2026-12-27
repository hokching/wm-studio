"""Execute plans and record one status per WorldMonitor operation."""

from __future__ import annotations

import json
import time
from collections.abc import Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor, as_completed

from wmcollect.httpclient import HttpClient
from wmcollect.keyed import _amadeus_offer_call
from wmcollect.models import Call, CallResult, Outcome, Plan
from wmcollect.redact import redact_url

_DEFERRED = {"reddit_listing", "copernicus_bearer"}
_SECRET_SAMPLE_KEYS = {
    "access_token",
    "refresh_token",
    "api_key",
    "apikey",
    "token",
    "APIKey",
    "registrationkey",
    "license_key",
}


def run_plans(
    plans: Sequence[Plan],
    *,
    client: HttpClient | None = None,
    secrets: list[str] | None = None,
    workers: int = 8,
) -> list[Outcome]:
    http = client or HttpClient()
    secret_values = [value for value in (secrets or []) if value]
    indexed = list(enumerate(plans))
    outcomes: list[Outcome | None] = [None] * len(plans)

    def _one(item: tuple[int, Plan]) -> tuple[int, Outcome]:
        index, plan = item
        started = time.monotonic()
        try:
            outcome = execute_plan(plan, http, secret_values)
        except Exception as exc:  # noqa: BLE001 - one bad source must not abort the other 269
            outcome = Outcome(
                plan=plan,
                status="fetch_failed",
                error=f"{type(exc).__name__}: {exc}"[:400],
                detail=plan.detail,
            )
        outcome.duration_ms = round((time.monotonic() - started) * 1000)
        return index, outcome

    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        futures = [pool.submit(_one, item) for item in indexed]
        done = 0
        for future in as_completed(futures):
            index, outcome = future.result()
            outcomes[index] = outcome
            done += 1
            elapsed = _format_duration(outcome.duration_ms)
            print(f"[{done:3}/{len(plans)}] {outcome.status:24} {elapsed:>7}  {outcome.plan.row.operation_id}", flush=True)
    completed = [item for item in outcomes if item is not None]
    slowest = sorted(
        (item for item in completed if item.duration_ms is not None and item.duration_ms >= 100),
        key=lambda item: item.duration_ms or 0,
        reverse=True,
    )[:10]
    if slowest:
        print("\nSlowest operations:", flush=True)
        for item in slowest:
            print(f"  {_format_duration(item.duration_ms):>7}  {item.status:24} {item.plan.row.operation_id}", flush=True)
    return completed


def _format_duration(duration_ms: int | None) -> str:
    if duration_ms is None:
        return "-"
    return f"{duration_ms / 1000:.2f}s"


def execute_plan(plan: Plan, client: HttpClient, secrets: list[str]) -> Outcome:
    if plan.disposition == "blocked_by_terms":
        return Outcome(plan=plan, status="blocked_by_terms", detail=plan.detail)
    if plan.disposition == "not_implementable":
        return Outcome(plan=plan, status="not_implementable", detail=plan.detail)
    if plan.disposition == "needs_key":
        return Outcome(
            plan=plan,
            status="implemented_needs_key",
            detail=_key_detail(plan),
        )
    if not plan.calls:
        return Outcome(plan=plan, status="fetch_failed", error="no_fetcher_registered", detail=plan.detail)

    results: list[CallResult] = []
    deferred: list[Call] = []
    for call in plan.calls:
        if _defer(call):
            deferred.append(call)
            continue
        results.extend(client.fetch(call, secrets))
    results.extend(_resolve_deferred(deferred, results, client, secrets))
    for result in results:
        result.sample = _scrub(result.sample)
        result.requested_url = redact_url(result.requested_url, secrets)
        result.final_url = redact_url(result.final_url, secrets)

    successes = [item for item in results if item.ok]
    errors = [f"{item.label}: {item.error}" for item in results if item.error]
    retrieved = successes[0].retrieved_at if successes else (results[0].retrieved_at if results else "")
    if successes:
        status = "fetched"
        kind = _best_kind(successes)
        detail = plan.detail
        if plan.missing_keys:
            detail = (detail + " " if detail else "") + "Still missing: " + ", ".join(plan.missing_keys) + "."
        if errors:
            detail = (detail + " " if detail else "") + "Partial failure: " + "; ".join(errors)
        return Outcome(
            plan=plan,
            status=status,
            results=results,
            content_kind=kind,
            error="; ".join(errors),
            retrieved_at=retrieved,
            detail=detail.strip(),
        )
    if plan.missing_keys:
        return Outcome(
            plan=plan,
            status="implemented_needs_key",
            results=results,
            error="; ".join(errors),
            retrieved_at=retrieved,
            detail=(_key_detail(plan) + " Keyless attempt failed: " + "; ".join(errors)).strip(),
        )
    return Outcome(
        plan=plan,
        status="fetch_failed",
        results=results,
        error="; ".join(errors) or "no_successful_response",
        retrieved_at=retrieved,
        detail=plan.detail,
    )


def _defer(call: Call) -> bool:
    if call.url == "amadeus-pending":
        return True
    if call.expand == "reddit_listing":
        return True
    if call.expand == "copernicus_bearer" and not (call.headers or {}).get("Authorization"):
        return True
    return False


def _resolve_deferred(deferred: list[Call], results: list[CallResult], client: HttpClient, secrets: list[str]) -> list[CallResult]:
    if not deferred:
        return []
    token = _access_token(results)
    extra: list[CallResult] = []
    for call in deferred:
        if call.url == "amadeus-pending":
            if not token:
                extra.append(_local_failure(call, "amadeus token request did not return an access_token"))
                continue
            offer = _amadeus_offer_call(token, call.label, call.note)
            extra.extend(client.fetch(offer, secrets + [token]))
            continue
        if call.expand == "reddit_listing":
            if not token:
                extra.append(_local_failure(call, "reddit token request did not return an access_token"))
                continue
            headers = dict(call.headers or {})
            headers["Authorization"] = f"Bearer {token}"
            authed = Call(
                call.method,
                call.url,
                call.label,
                params=call.params,
                headers=headers,
                note=call.note,
            )
            extra.extend(client.fetch(authed, secrets + [token]))
            continue
        if call.expand == "copernicus_bearer":
            if not token:
                extra.append(_local_failure(call, "copernicus token request did not return an access_token"))
                continue
            headers = dict(call.headers or {})
            headers["Authorization"] = f"Bearer {token}"
            authed = Call(
                call.method,
                call.url,
                call.label,
                params=call.params,
                headers=headers,
                note=call.note,
            )
            extra.extend(client.fetch(authed, secrets + [token]))
    return extra


def _local_failure(call: Call, error: str) -> CallResult:
    return CallResult(
        label=call.label,
        requested_url=call.url,
        final_url="",
        status=None,
        content_type="",
        nbytes=0,
        truncated=False,
        content_kind="",
        sample=None,
        ok=False,
        error=error,
        retrieved_at="",
        robots="n/a",
        note=call.note,
    )


def _access_token(results: list[CallResult]) -> str:
    for result in results:
        found = _find_key(result.sample, "access_token")
        if isinstance(found, str) and found:
            return found
    return ""


def _find_key(value, key: str):
    if isinstance(value, dict):
        if key in value and isinstance(value[key], str):
            return value[key]
        for item in value.values():
            found = _find_key(item, key)
            if found:
                return found
    if isinstance(value, list):
        for item in value:
            found = _find_key(item, key)
            if found:
                return found
    return None


def _scrub(value):
    if isinstance(value, dict):
        cleaned = {}
        for key, item in value.items():
            if key in _SECRET_SAMPLE_KEYS or key.lower() in _SECRET_SAMPLE_KEYS:
                cleaned[key] = "REDACTED"
            else:
                cleaned[key] = _scrub(item)
        return cleaned
    if isinstance(value, list):
        return [_scrub(item) for item in value]
    return value


def _best_kind(results: list[CallResult]) -> str:
    rank = {"dataset": 5, "feed": 4, "binary": 3, "official_page": 2, "metadata": 1}
    best = ""
    score = -1
    for result in results:
        value = rank.get(result.content_kind, 0)
        if value > score:
            score = value
            best = result.content_kind
    return best


def _key_detail(plan: Plan) -> str:
    names = ", ".join(plan.missing_keys)
    signup = plan.signup_url or "not named in the source map"
    note = plan.signup_note or "The client is implemented and was not called."
    return f"Needs {names}. Signup: {signup}. {note}"


def snapshot_document(outcome: Outcome) -> dict:
    row = outcome.plan.row
    return {
        "worldmonitor_operation_id": row.operation_id,
        "source_name": row.alternative_name,
        "source_url": row.alternative_url,
        "retrieved_at": outcome.retrieved_at,
        "duration_ms": outcome.duration_ms,
        "access": row.access,
        "fit": row.fit,
        "license_or_terms": row.license_or_terms,
        "confidence": row.confidence,
        "status": outcome.status,
        "content_kind": outcome.content_kind,
        "proxy": False,
        "missing_keys": outcome.plan.missing_keys,
        "detail": outcome.detail,
        "calls": [_call_dict(item) for item in outcome.results],
    }


def _call_dict(result: CallResult) -> dict:
    sample = result.sample
    return {
        "label": result.label,
        "requested_url": result.requested_url,
        "final_url": result.final_url,
        "status": result.status,
        "content_type": result.content_type,
        "bytes": result.nbytes,
        "truncated": result.truncated,
        "content_kind": result.content_kind,
        "ok": result.ok,
        "error": result.error,
        "retrieved_at": result.retrieved_at,
        "robots": result.robots,
        "shared_retrieval": result.shared,
        "note": result.note,
        "sample": sample,
    }
