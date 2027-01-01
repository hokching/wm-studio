"""Background reading: uploads when they arrived, repository copies otherwise."""

from __future__ import annotations

import json
from pathlib import Path

from wmcollect.catalog import load_catalog
from wmcollect.studio.files import locate
from wmcollect.studio.markdown import render_markdown


# filename, title, section, group, repo paths, note when a repository copy is used
_DOCS = [
    (
        "worldmonitor-openapi.yaml",
        "WorldMonitor OpenAPI bundle",
        "spec",
        "",
        [],
        "Unified OpenAPI 3.1.0 bundle. The studio does not reconstruct this file.",
    ),
    (
        "worldmonitor-ops-descriptions.txt",
        "Operation descriptions from the spec",
        "spec",
        "",
        [],
        "Descriptions extracted from the OpenAPI bundle. The studio does not write a substitute.",
    ),
    (
        "worldmonitor-free-alternatives.md",
        "Free and open alternatives",
        "background",
        "",
        ["catalog/worldmonitor-free-alternatives.md"],
        "Research brief for the 270-row source map.",
    ),
    (
        "worldmonitor-free-alternatives.csv",
        "Alternatives table",
        "background",
        "",
        ["catalog/worldmonitor-free-alternatives.csv"],
        "One row for each of the 270 operations.",
    ),
    (
        "worldmonitor-case-handoff.md",
        "Collector handoff",
        "background",
        "",
        [],
        "Earlier collector handoff.",
    ),
    (
        "api-key-requirements.md",
        "API key requirements",
        "background",
        "",
        [],
        "Key research. The studio does not sign up for keys.",
    ),
    (
        "not-implemented-assessment.md",
        "Assessment of the 88",
        "background",
        "",
        [],
        "Assessment of building the 88 product-only operations.",
    ),
    (
        "ten-ops-actual-results.md",
        "Actual values, 10 no-argument operations",
        "explained",
        "The 10 no-argument operations",
        [],
        "Recorded values. Webhook secrets in this file are already redacted.",
    ),
    (
        "ten-ops-second-input-results.md",
        "Second input, 10 no-argument operations",
        "explained",
        "The 10 no-argument operations",
        [],
        "Second recorded input for those 10 operations.",
    ),
    (
        "ten-ops-explained.md",
        "Explanation of the 10",
        "explained",
        "The 10 no-argument operations",
        [],
        "Explanation of the 10 no-argument operations.",
    ),
    (
        "eighteen-ops-actual-results.md",
        "Actual values, 18 operations",
        "explained",
        "The 18 operations",
        [],
        "Recorded values for the 18 operations.",
    ),
    (
        "eighteen-ops-explained.md",
        "Explanation of the 18",
        "explained",
        "The 18 operations",
        [],
        "Explanation of the 18 operations.",
    ),
    (
        "eighteen-ops-purpose-and-results.md",
        "Purpose and results, 18 operations",
        "explained",
        "The 18 operations",
        [],
        "Purpose and results for the 18 operations.",
    ),
    (
        "remaining-ops-actual-results.md",
        "Actual values, the other 60",
        "explained",
        "The other 60 of the 88",
        [],
        "Recorded values for the other 60 operations.",
    ),
    (
        "remaining-ops-explained.md",
        "Explanation of the other 60",
        "explained",
        "The other 60 of the 88",
        [],
        "Explanation of the other 60 operations.",
    ),
    (
        "ANALOGUES.md",
        "Local analogues report (attached)",
        "explained",
        "Already in this repository",
        ["reference/ANALOGUES.md", "coverage/ANALOGUES.md"],
        "Attached analogues report. Implemented means the local handler ran. It does not mean the body is a WorldMonitor product.",
    ),
]

_REPO_DOCS = [
    (
        "readme",
        "README.md",
        "Collector documentation",
        "background",
        "",
        ["README.md"],
        "How this repository collects and what the statuses mean.",
    ),
    (
        "analytics-modules",
        "analytics-modules.md",
        "Intelligence & Market Analytics Modules",
        "background",
        "",
        ["docs/analytics-modules.md"],
        "Guide to the 6 built-in WM Studio analytics panels, sub-tabs, formulas, and upstream sources.",
    ),
    (
        "coverage-report",
        "COVERAGE.md",
        "Coverage report, 10 December 2026",
        "background",
        "",
        ["coverage/COVERAGE.md"],
        "Status counts from the collector run stored in this repository.",
    ),
    (
        "analogues-coverage",
        "ANALOGUES.md",
        "Local analogues report generated in this repository",
        "explained",
        "Already in this repository",
        ["coverage/ANALOGUES.md"],
        "Written by wmcollect.products into coverage/ANALOGUES.md. Implemented means the local handler ran.",
    ),
    (
        "implemented-51",
        "IMPLEMENTED-51.md",
        "51 analogues checked against stored snapshots",
        "explained",
        "Already in this repository",
        ["coverage/IMPLEMENTED-51.md"],
        "Classification of the implemented analogues. Not a WorldMonitor score.",
    ),
    (
        "openapi-index",
        "openapi-operation-index.json",
        "OpenAPI operation index",
        "spec",
        "",
        ["catalog/openapi-operation-index.json"],
        "Index stored with the collector. This is not the OpenAPI YAML.",
    ),
]

_SECTION_TITLES = {
    "spec": "Original spec and operation listing",
    "background": "Alternatives and collector background",
    "explained": "Explanations and recorded values",
}


def document_index(root: Path) -> dict:
    root = Path(root)
    entries = [_attached(root, *item) for item in _DOCS]
    entries.extend(_repository(root, *item) for item in _REPO_DOCS)
    entries.append(_operation_listing(root))
    entries.append(_archive_note(root))
    missing = [item["filename"] for item in entries if item["missing"] and item["filename"]]
    sections = []
    for section_id, title in _SECTION_TITLES.items():
        docs = [item for item in entries if item["section"] == section_id]
        groups: list[dict] = []
        for doc in docs:
            group_title = doc["group"]
            if not groups or groups[-1]["title"] != group_title:
                groups.append({"title": group_title, "docs": []})
            groups[-1]["docs"].append({key: value for key, value in doc.items() if key != "section"})
        sections.append(
            {
                "id": section_id,
                "title": title,
                "intro": _intro(section_id, docs),
                "groups": groups,
            }
        )
    return {"sections": sections, "missing": missing}


def read_document(root: Path, document_id: str) -> dict | None:
    index = document_index(root)
    for section in index["sections"]:
        for group in section["groups"]:
            for doc in group["docs"]:
                if doc["id"] != document_id:
                    continue
                return _load(root, doc)
    return None


def _attached(root, filename, title, section, group, repo_paths, note) -> dict:
    path, source = locate(root, filename, [f"reference/{filename}", *repo_paths])
    present = path is not None
    return {
        "id": _slug(filename),
        "section": section,
        "group": group,
        "title": title,
        "filename": filename,
        "missing": not present,
        "source": source,
        "path": _relative(root, path),
        "note": note if present else f"{filename} was not in uploads/ and there is no copy in the repository. {note}",
        "format": _format(filename),
    }


def _repository(root, document_id, filename, title, section, group, repo_paths, note) -> dict:
    path, source = locate(root, filename, repo_paths)
    return {
        "id": document_id,
        "section": section,
        "group": group,
        "title": title,
        "filename": filename,
        "missing": path is None,
        "source": source if path is not None else "absent",
        "path": _relative(root, path),
        "note": note if path is not None else f"{filename} is not in this repository.",
        "format": _format(filename),
    }


def _operation_listing(root: Path) -> dict:
    catalog = root / "catalog" / "worldmonitor-free-alternatives.csv"
    return {
        "id": "operation-listing",
        "section": "spec",
        "group": "",
        "title": "Operation listing from the alternatives catalog",
        "filename": "worldmonitor-free-alternatives.csv",
        "missing": not catalog.is_file(),
        "source": "repository" if catalog.is_file() else "absent",
        "path": "catalog/worldmonitor-free-alternatives.csv" if catalog.is_file() else None,
        "note": (
            "Built from catalog/worldmonitor-free-alternatives.csv, the 270-row map already in the repository. "
            "worldmonitor-ops-descriptions.txt is a separate file and is not reconstructed here."
        ),
        "format": "markdown",
    }


def _archive_note(root: Path) -> dict:
    directory = root / "reference" / "snapshots-2026-12-12"
    names = sorted(path.name for path in directory.glob("*.json")) if directory.is_dir() else []
    tar_path, tar_source = locate(root, "full-retest-20261212-snapshots.tar.gz")
    if names:
        dates = _retrieval_days(directory)
        date_text = ", ".join(f"{count} retrieved {day}" for day, count in sorted(dates.items()))
        note = (
            f"{len(names)} JSON files from full-retest-20261212-snapshots.tar.gz are stored as run retest-2026-12-12. "
            f"Retrieval dates inside those files: {date_text}. "
            "The 117 files in coverage/snapshots were retrieved on 10 December 2026 and stay that run."
        )
        return {
            "id": "snapshot-archive",
            "section": "explained",
            "group": "12 December 2026 snapshots",
            "title": "12 December 2026 snapshot archive",
            "filename": "full-retest-20261212-snapshots.tar.gz",
            "missing": False,
            "source": "repository",
            "path": "reference/snapshots-2026-12-12",
            "note": note,
            "format": "text",
        }
    if tar_path is None:
        note = (
            "full-retest-20261212-snapshots.tar.gz was not in uploads/ and is not in the repository. "
            "The studio keeps the 117 collector snapshots already in coverage/snapshots. "
            "Their retrieved_at dates are 10 December 2026. That set is not relabeled as the 12 December retest."
        )
        source = "absent"
        stored = None
    else:
        note = f"The archive is on disk at {tar_path}. The studio imports its JSON files as their own stored run."
        source = tar_source
        stored = tar_path
    return {
        "id": "snapshot-archive",
        "section": "explained",
        "group": "12 December 2026 snapshots",
        "title": "12 December 2026 snapshot archive",
        "filename": "full-retest-20261212-snapshots.tar.gz",
        "missing": tar_path is None,
        "source": source,
        "path": _relative(root, stored),
        "note": note,
        "format": "text",
    }


def _retrieval_days(directory: Path) -> dict[str, int]:
    import re
    from collections import Counter

    counts: Counter[str] = Counter()
    for path in directory.glob("*.json"):
        head = path.read_bytes()[:1200].decode("utf-8", "replace")
        match = re.search(r'"retrieved_at": "([^"]+)"', head)
        day = match.group(1)[:10] if match else "unknown"
        counts[day] += 1
    return dict(counts)


def _load(root: Path, doc: dict) -> dict:
    payload = dict(doc)
    payload["text"] = ""
    payload["html"] = ""
    if doc["id"] == "operation-listing" and not doc["missing"]:
        payload["text"] = _listing_markdown(root)
        payload["html"] = render_markdown(payload["text"])
        return payload
    if doc["missing"] or not doc.get("path"):
        return payload
    path = Path(doc["path"])
    if not path.is_absolute():
        path = root / path
    if path.is_dir():
        names = sorted(item.name for item in path.glob("*.json"))
        payload["text"] = "\n".join(names)
        payload["missing"] = not names
        return payload
    if not path.is_file():
        payload["missing"] = True
        payload["text"] = ""
        return payload
    if path.suffix == ".gz":
        payload["text"] = _archive_listing(path)
        return payload
    text = path.read_text(encoding="utf-8", errors="replace")
    payload["text"] = text
    if doc["format"] == "markdown":
        payload["html"] = render_markdown(text)
    elif doc["format"] == "json":
        try:
            payload["text"] = json.dumps(json.loads(text), indent=2)
        except json.JSONDecodeError:
            payload["text"] = text
        if doc["id"] == "openapi-index":
            payload["note"] = _index_note(text, doc["note"])
    return payload


def _listing_markdown(root: Path) -> str:
    rows = load_catalog(root / "catalog" / "worldmonitor-free-alternatives.csv")
    lines = [
        "# Operation listing",
        "",
        "Source: `catalog/worldmonitor-free-alternatives.csv` in this repository. 270 operations.",
        "",
        "The uploaded `worldmonitor-ops-descriptions.txt` is not copied into this listing. Each `what_it_does` line is the catalog text.",
        "",
    ]
    service = None
    for row in rows:
        if row.service != service:
            service = row.service
            lines.extend(["", f"## {service}", ""])
        lines.append(f"### {row.operation_id}")
        lines.append("")
        lines.append(f"`{row.method} {row.path}`")
        lines.append("")
        lines.append(row.what_it_does)
        lines.append("")
        lines.append(f"Alternative: {row.alternative_name}")
        if row.alternative_url:
            lines.append("")
            lines.append(row.alternative_url)
        lines.append("")
        lines.append(f"Access `{row.access}`, fit `{row.fit}`, confidence `{row.confidence}`.")
        lines.append("")
    return "\n".join(lines)


def _archive_listing(path: Path) -> str:
    import tarfile

    try:
        with tarfile.open(path, "r:gz") as archive:
            names = [member.name for member in archive.getmembers() if member.isfile()]
    except (tarfile.TarError, OSError) as exc:
        return f"The archive is present but could not be read: {exc}"
    json_names = [name for name in names if name.endswith(".json")]
    lines = [
        f"Archive: {path.name}",
        f"Files: {len(names)}",
        f"JSON files: {len(json_names)}",
        "",
        *json_names,
    ]
    return "\n".join(lines)


def _index_note(text: str, base: str) -> str:
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        return base
    operations = parsed.get("operations") or []
    shifted = 0
    for position, item in enumerate(operations[:-1]):
        if item.get("summary") == operations[position + 1].get("operation_id"):
            shifted += 1
    extra = ""
    ids = {item.get("operation_id") for item in operations}
    if "ChokepointDisruptionWebhook" in ids:
        extra = " ChokepointDisruptionWebhook is in this index and is not in the 270-row map. This app does not fetch it."
    if shifted:
        return (
            f"{base} In this file, {shifted} of {max(len(operations) - 1, 1)} summaries equal the next operation id, "
            "so those summary fields are not descriptions. The catalog's what_it_does text is the description stored here. "
            f"The index lists {len(operations)} ids.{extra}"
        )
    return base + extra


def _intro(section_id: str, docs: list[dict]) -> str:
    absent = [doc["filename"] for doc in docs if doc["missing"] and doc["filename"]]
    present = [doc["title"] for doc in docs if not doc["missing"]]
    if section_id == "spec":
        lead = "The original WorldMonitor spec and the operation listing, using files on disk only."
    elif section_id == "background":
        lead = "The alternatives map and the collector's own write-up."
    else:
        lead = (
            "Explanations and recorded values. A products-module status of implemented means the local handler ran. "
            "It does not mean the body is a WorldMonitor product."
        )
    parts = [lead]
    if present:
        parts.append("On disk: " + "; ".join(present) + ".")
    if absent:
        parts.append("Not on disk, and not invented here: " + ", ".join(absent) + ".")
    return " ".join(parts)


def _format(filename: str) -> str:
    suffix = Path(filename).suffix.lower()
    if suffix == ".md":
        return "markdown"
    if suffix == ".csv":
        return "csv"
    if suffix == ".json":
        return "json"
    return "text"


def _slug(filename: str) -> str:
    stem = Path(filename).name.lower()
    return "".join(character if character.isalnum() else "-" for character in stem).strip("-")


def _relative(root: Path, path: Path | None) -> str | None:
    if path is None:
        return None
    try:
        return str(path.relative_to(root))
    except ValueError:
        return str(path)
