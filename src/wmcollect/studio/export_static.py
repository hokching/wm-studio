"""Export WM Studio as a self-contained static site for Cloudflare Pages or any static host.

Reads only local stored snapshots, local product analogues, and reference documents.
Never calls ``api.worldmonitor.app`` or any upstream network endpoint.
"""

from __future__ import annotations

import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from wmcollect.studio.archive import Studio
from wmcollect.studio.dashboard import HKT, build_dashboard
from wmcollect.studio.documents import document_index, read_document
from wmcollect.studio.server import STATIC

# Stay safely under Cloudflare Pages' 25 MiB per-file ceiling.
_MAX_STATIC_FILE_BYTES = 20 * 1024 * 1024

_CLOUDFLARE_HEADERS = """/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: DENY

/
  Cache-Control: public, max-age=0, must-revalidate

/index.html
  Cache-Control: public, max-age=0, must-revalidate

/static/vendor/*
  Cache-Control: public, max-age=31536000, immutable

/static/*
  Cache-Control: public, max-age=3600

/api/trigger
  Cache-Control: no-store, max-age=0

/api/*
  Cache-Control: public, max-age=60
"""

_CLOUDFLARE_REDIRECTS = """/index.html / 301
"""


def _write_json(path: Path, payload: Any) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    if len(raw) > _MAX_STATIC_FILE_BYTES:
        fallback = {
            "omitted_for_static_size_limit": True,
            "size_bytes": len(raw),
            "limit_bytes": _MAX_STATIC_FILE_BYTES,
            "note": "Raw payload exceeded the 20 MiB static-host safety cap and was omitted from the static export.",
        }
        raw = json.dumps(fallback, separators=(",", ":")).encode("utf-8")
    path.write_bytes(raw)
    return len(raw)


def _inject_static_mode_flag(html: str) -> str:
    snippet = (
        '  <meta name="wm-static-mode" content="true">\n'
        '  <script>window.__WM_STATIC_MODE__ = true;</script>\n'
    )
    anchor = '  <script src="/static/app.js'
    if anchor in html:
        return html.replace(anchor, snippet + anchor, 1)
    if "</head>" in html:
        return html.replace("</head>", snippet + "</head>", 1)
    return html + "\n" + snippet


def _bust_static_asset_urls(html: str, static_dir: Path) -> str:
    """Append a short SHA-256 content hash query param to first-party JS/CSS assets."""
    for name in ("app.css", "map.js", "dashboard.js", "app.js"):
        asset = static_dir / name
        if not asset.is_file():
            continue
        digest = hashlib.sha256(asset.read_bytes()).hexdigest()[:10]
        html = html.replace(f'"/static/{name}"', f'"/static/{name}?v={digest}"')
    return html


def export_static(
    root: str | Path,
    out_dir: str | Path,
    *,
    work_dir: str | Path | None = None,
    include_run_bodies: bool = True,
    include_docs: bool = True,
    env: dict | None = None,
) -> dict:
    """Build a complete static Cloudflare Pages directory from stored WM Studio data."""
    root_path = Path(root).resolve()
    target = Path(out_dir).resolve()
    studio = Studio(root_path, work_dir=Path(work_dir) if work_dir is not None else None, env=env)

    # Clean and recreate output directory cleanly (never delete root itself).
    if target == root_path:
        raise ValueError("Refusing to export directly over the repository root.")
    if target.exists():
        shutil.rmtree(target)
    target.mkdir(parents=True, exist_ok=True)

    # 1. Copy static assets (CSS, JS, SVG, vendored MapLibre + Globe + Earth textures)
    static_dest = target / "static"
    shutil.copytree(STATIC, static_dest)

    # 2. Write static-mode index.html at site root with content-hashed JS/CSS URLs
    index_html = (STATIC / "index.html").read_text(encoding="utf-8")
    index_html = _bust_static_asset_urls(index_html, static_dest)
    (target / "index.html").write_text(_inject_static_mode_flag(index_html), encoding="utf-8")

    # 3. Write Cloudflare Pages headers & redirects
    (target / "_headers").write_text(_CLOUDFLARE_HEADERS, encoding="utf-8")
    (target / "_redirects").write_text(_CLOUDFLARE_REDIRECTS, encoding="utf-8")

    api_dir = target / "api"
    json_files = 0

    # 4. Dashboard payloads (default + every switchable run)
    default_dash = build_dashboard(studio)
    default_dash["static_export"] = True
    _write_json(api_dir / "dashboard.json", default_dash)
    json_files += 1

    runs = studio.list_runs()
    for run in runs:
        run_id = run["id"]
        if run_id == "repo-products-2026-12-12":
            continue
        run_dash = build_dashboard(studio, run_id=run_id)
        run_dash["static_export"] = True
        _write_json(api_dir / "dashboard" / f"{run_id}.json", run_dash)
        json_files += 1

    # 5. Operations inventory (270 ops)
    inventory = studio.inventory()
    inventory["static_export"] = True
    _write_json(api_dir / "operations.json", inventory)
    json_files += 1

    # 6. Stored runs index, per-run summaries, and optional per-operation JSON bodies
    _write_json(api_dir / "runs.json", {"runs": runs, "archive": studio.archive_status, "static_export": True})
    json_files += 1

    exported_bodies = 0
    for run in runs:
        run_id = run["id"]
        detail = studio.run_detail(run_id)
        _write_json(api_dir / "runs" / f"{run_id}.json", detail)
        json_files += 1
        if include_run_bodies:
            for op in detail.get("operations") or []:
                op_id = op.get("operation_id")
                if not op_id:
                    continue
                try:
                    record = studio.operation(run_id, op_id)
                except KeyError:
                    continue
                _write_json(api_dir / "runs" / run_id / "operations" / f"{op_id}.json", record)
                json_files += 1
                exported_bodies += 1

    # 7. Reference docs index and document payloads
    exported_docs = 0
    if include_docs:
        doc_idx = document_index(studio.root)
        _write_json(api_dir / "docs.json", doc_idx)
        json_files += 1
        for section in doc_idx.get("sections") or []:
            for group in section.get("groups") or []:
                for doc_meta in group.get("docs") or []:
                    doc_id = doc_meta.get("id")
                    if not doc_id:
                        continue
                    doc = read_document(studio.root, doc_id)
                    if doc is not None:
                        _write_json(api_dir / "docs" / f"{doc_id}.json", doc)
                        json_files += 1
                        exported_docs += 1

    # 8. Export summary manifest
    all_files = [p for p in target.rglob("*") if p.is_file()]
    total_bytes = sum(p.stat().st_size for p in all_files)
    summary = {
        "exported_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "exported_at_hkt": datetime.now(HKT).strftime("%Y-%m-%d %H:%M HKT"),
        "worldmonitor_called": False,
        "static_export": True,
        "out_dir": str(target),
        "active_run_id": default_dash.get("active_run_id") or "",
        "runs_exported": len(runs),
        "operation_bodies_exported": exported_bodies,
        "docs_exported": exported_docs,
        "json_files": json_files,
        "total_files": len(all_files) + 1,
        "total_bytes": total_bytes,
    }
    _write_json(target / "export-manifest.json", summary)
    return summary
