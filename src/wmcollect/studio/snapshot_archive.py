"""Save a collector snapshot directory as a dated run folder for accumulated history.

Used by GitHub Actions (on the dedicated ``snapshots`` branch) so every fresh
fetch is preserved in its own ``runs/live-YYYYMMDD-HHMM/`` folder and shows up
automatically in the Cloudflare Pages Snapshot Run dropdown.
"""

from __future__ import annotations

import argparse
import json
import shutil
from datetime import datetime, timedelta, timezone
from pathlib import Path

from wmcollect.studio.records import present_document

_HKT = timezone(timedelta(hours=8))


def archive_snapshot_dir(
    snapshot_dir: str | Path,
    runs_dir: str | Path,
    *,
    now: datetime | None = None,
    keep: int = 30,
    op_set: str = "all",
) -> dict:
    """Copy ``snapshot_dir/*.json`` into ``runs_dir/live-YYYYMMDD-HHMM/`` and prune old ``live-*`` runs."""
    src = Path(snapshot_dir)
    dest_root = Path(runs_dir)
    if not src.is_dir():
        raise FileNotFoundError(f"Snapshot directory not found: {src}")

    mode = (op_set or "all").strip().lower()
    moment = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    suffix = f"-{mode}" if mode in {"fast", "slow"} else ""
    run_id = moment.strftime("live-%Y%m%d-%H%M") + suffix
    iso_now = moment.replace(microsecond=0).isoformat().replace("+00:00", "Z")
    hkt_label = moment.astimezone(_HKT).strftime("%Y-%m-%d %H:%M HKT")
    mode_tag = f" [{mode}]" if mode in {"fast", "slow"} else ""

    run_dir = dest_root / run_id
    ops_dir = run_dir / "operations"
    ops_dir.mkdir(parents=True, exist_ok=True)

    op_ids: list[str] = []
    for path in sorted(src.glob("*.json")):
        try:
            doc = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        if not isinstance(doc, dict):
            continue
        record = present_document(doc, kind="collector")
        op_id = path.stem
        (ops_dir / f"{op_id}.json").write_text(
            json.dumps(record, separators=(",", ":"), ensure_ascii=False),
            encoding="utf-8",
        )
        op_ids.append(op_id)

    manifest = {
        "id": run_id,
        "title": f"Live fetch{mode_tag} ({hkt_label})",
        "created_at": iso_now,
        "finished_at": iso_now,
        "updated_at": iso_now,
        "status": "complete",
        "origin": "fetch",
        "op_set": mode,
        "note": (
            f"Scheduled or manual GitHub Actions fetch ({mode} op set) completed {hkt_label} "
            f"({len(op_ids)} collector snapshots stored). WorldMonitor API was not called."
        ),
        "warnings": [],
        "operation_ids": op_ids,
        "completed": len(op_ids),
        "total": len(op_ids),
        "error": "",
    }
    (run_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    pruned: list[str] = []
    if keep > 0 and dest_root.is_dir():
        live_dirs = sorted(
            [p for p in dest_root.iterdir() if p.is_dir() and p.name.startswith("live-")],
            key=lambda p: p.name,
            reverse=True,
        )
        for old in live_dirs[keep:]:
            shutil.rmtree(old)
            pruned.append(old.name)

    return {"run_id": run_id, "count": len(op_ids), "pruned": pruned, "manifest": manifest}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Archive coverage/snapshots into a dated Studio run folder.")
    parser.add_argument("--snapshots", default="coverage/snapshots")
    parser.add_argument("--runs-dir", default="data/studio/runs")
    parser.add_argument("--keep", type=int, default=30, help="Keep only the latest N live-* run folders.")
    parser.add_argument("--op-set", default="all", help="Operation set label: all, fast, or slow.")
    args = parser.parse_args(argv)
    result = archive_snapshot_dir(args.snapshots, args.runs_dir, keep=args.keep, op_set=args.op_set)
    print(f"Archived {result['count']} snapshots as {result['run_id']} (pruned {len(result['pruned'])} old runs).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
