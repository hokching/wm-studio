"""Write the coverage report: CSV, JSON, SQLite, Markdown, and snapshots."""

from __future__ import annotations

import csv
import json
import sqlite3
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

from wmcollect.models import Outcome
from wmcollect.runner import snapshot_document

STATUS_ORDER = (
    "fetched",
    "implemented_needs_key",
    "blocked_by_terms",
    "not_implementable",
    "fetch_failed",
)


def write_report(outcomes: list[Outcome], out_dir: str | Path) -> dict[str, int]:
    root = Path(out_dir)
    snap_dir = root / "snapshots"
    snap_dir.mkdir(parents=True, exist_ok=True)
    retrieved = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    rows = [_row(outcome, snap_dir) for outcome in outcomes]
    counts = Counter(row["status"] for row in rows)
    (root / "coverage.json").write_text(
        json.dumps({"generated_at": retrieved, "counts": dict(counts), "operations": rows}, indent=2),
        encoding="utf-8",
    )
    _write_csv(root / "coverage.csv", rows)
    _write_sqlite(root / "coverage.sqlite", rows)
    (root / "COVERAGE.md").write_text(_markdown(rows, counts, retrieved), encoding="utf-8")
    return dict(counts)


def _row(outcome: Outcome, snap_dir: Path) -> dict[str, str]:
    row = outcome.plan.row
    snapshot_path = ""
    if outcome.results:
        document = snapshot_document(outcome)
        path = snap_dir / f"{row.operation_id}.json"
        path.write_text(json.dumps(document, indent=2), encoding="utf-8")
        snapshot_path = str(path)
    statuses = sorted({str(item.status) for item in outcome.results if item.status})
    return {
        "operation_id": row.operation_id,
        "service": row.service,
        "method": row.method,
        "path": row.path,
        "what_it_does": row.what_it_does,
        "access": row.access,
        "fit": row.fit,
        "confidence": row.confidence,
        "status": outcome.status,
        "content_kind": outcome.content_kind,
        "alternative_name": row.alternative_name,
        "alternative_url": row.alternative_url,
        "license_or_terms": row.license_or_terms,
        "env_vars": " ".join(outcome.plan.missing_keys),
        "signup_url": outcome.plan.signup_url,
        "http_status": " ".join(statuses),
        "retrieved_at": outcome.retrieved_at,
        "duration_ms": "" if outcome.duration_ms is None else str(outcome.duration_ms),
        "snapshot_path": snapshot_path,
        "error": outcome.error,
        "proxy_links": " ".join(item["url"] for item in outcome.plan.proxy_links),
        "detail": outcome.detail,
    }


def _write_csv(path: Path, rows: list[dict[str, str]]) -> None:
    fieldnames = list(rows[0].keys()) if rows else ["operation_id"]
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _write_sqlite(path: Path, rows: list[dict[str, str]]) -> None:
    if path.exists():
        path.unlink()
    connection = sqlite3.connect(path)
    try:
        columns = list(rows[0].keys())
        definitions = ", ".join(f"{name} TEXT" for name in columns)
        connection.execute(f"CREATE TABLE coverage ({definitions})")
        placeholders = ", ".join("?" for _ in columns)
        connection.executemany(
            f"INSERT INTO coverage VALUES ({placeholders})",
            [tuple(row[name] for name in columns) for row in rows],
        )
        connection.commit()
    finally:
        connection.close()


def _markdown(rows: list[dict[str, str]], counts: Counter, retrieved: str) -> str:
    lines = [
        "# Coverage report",
        "",
        f"Generated {retrieved}.",
        "",
        "This is a data archive of free and open substitutes. It is not investment advice, and it does not reproduce WorldMonitor scores, nowcasts, or briefs.",
        "",
        f"Operations in the source map: **{len(rows)}**.",
        "",
        "## Status counts",
        "",
        "| Status | Operations |",
        "|---|---:|",
    ]
    for status in STATUS_ORDER:
        lines.append(f"| `{status}` | {counts.get(status, 0)} |")
    other = sum(value for key, value in counts.items() if key not in STATUS_ORDER)
    if other:
        lines.append(f"| other | {other} |")
    lines.append("")
    fetched = [row for row in rows if row["status"] == "fetched"]
    kinds = Counter(row["content_kind"] or "unspecified" for row in fetched)
    lines.extend(["## What fetched means here", ""])
    if fetched:
        lines.append("| Content | Fetched operations |")
        lines.append("|---|---:|")
        for name, value in kinds.most_common():
            lines.append(f"| `{name}` | {value} |")
        lines.append("")
        lines.append(
            "`dataset` and `feed` are machine-readable samples. `official_page` is the named public page when that is what the source publishes. "
            "`metadata` is a catalog or SDMX structure rather than observations. `binary` is a file that was not parsed."
        )
    else:
        lines.append("No operation returned a successful sample on this run.")
    lines.append("")
    lines.extend(_keys_section(rows))
    lines.extend(_failures(rows))
    lines.extend(_blocked(rows))
    lines.extend(_gaps(rows))
    lines.append("WorldMonitor's own API was not called.")
    lines.append("")
    return "\n".join(lines)


def _keys_section(rows: list[dict[str, str]]) -> list[str]:
    from wmcollect.keyed import key_specs

    grouped: dict[str, list[str]] = defaultdict(list)
    signups: dict[str, str] = {}
    for spec in key_specs().values():
        for name in spec.preferred_env():
            signups.setdefault(name, spec.signup_url)
    for row in rows:
        if not row["env_vars"]:
            continue
        for name in row["env_vars"].split():
            grouped[name].append(row["operation_id"])
            if row["signup_url"]:
                signups.setdefault(name, row["signup_url"])
    lines = ["## Keys that would unlock or extend sources", ""]
    if not grouped:
        lines.append("No missing keys on this run.")
        lines.append("")
        return lines
    lines.append("| Environment variable | Operations | Signup |")
    lines.append("|---|---:|---|")
    for name, ops in sorted(grouped.items(), key=lambda item: (-len(item[1]), item[0])):
        lines.append(f"| `{name}` | {len(ops)} | {signups.get(name, '')} |")
    lines.append("")
    for name, ops in sorted(grouped.items()):
        lines.append(f"- `{name}`: {', '.join(ops)}")
    lines.append("")
    return lines


def _failures(rows: list[dict[str, str]]) -> list[str]:
    failed = [row for row in rows if row["status"] == "fetch_failed"]
    lines = ["## Fetch failures", ""]
    if not failed:
        lines.append("None.")
        lines.append("")
        return lines
    for row in failed:
        lines.append(f"- `{row['operation_id']}` ({row['alternative_name']}): {row['error'] or row['detail']}")
    lines.append("")
    return lines


def _blocked(rows: list[dict[str, str]]) -> list[str]:
    blocked = [row for row in rows if row["status"] == "blocked_by_terms"]
    lines = ["## Blocked by terms", ""]
    for row in blocked:
        lines.append(f"- `{row['operation_id']}`: {row['detail']}")
    lines.append("")
    return lines


def _gaps(rows: list[dict[str, str]]) -> list[str]:
    gaps = [row for row in rows if row["status"] == "not_implementable"]
    by_service: dict[str, list[str]] = defaultdict(list)
    for row in gaps:
        by_service[row["service"]].append(row["operation_id"])
    lines = [
        "## Product-only gaps",
        "",
        f"{len(gaps)} operations have no public equivalent of the WorldMonitor function. Proxies, when the map names inputs, are in `proxy_links` and are labeled proxies.",
        "",
    ]
    for service in sorted(by_service):
        ids = ", ".join(f"`{item}`" for item in by_service[service])
        lines.append(f"- **{service}** ({len(by_service[service])}): {ids}")
    lines.append("")
    return lines
