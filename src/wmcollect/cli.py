"""Command line entry point."""

from __future__ import annotations

import argparse
import os
from pathlib import Path

from wmcollect.catalog import load_catalog
from wmcollect.classify import build_plans
from wmcollect.keyed import key_specs
from wmcollect.report import write_report
from wmcollect.runner import run_plans


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="wmcollect", description="Collect free and open substitutes for WorldMonitor operations.")
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("run", help="Fetch open sources and write the coverage report.")
    run.add_argument("--catalog", default="catalog/worldmonitor-free-alternatives.csv")
    run.add_argument("--out", default="coverage")
    run.add_argument("--workers", type=int, default=6)
    run.add_argument(
        "--only",
        nargs="+",
        default=None,
        help="Only fetch these WorldMonitor operation_id values.",
    )
    args = parser.parse_args(argv)
    if args.command == "run":
        rows = load_catalog(args.catalog)
        plans = build_plans(rows, os.environ)
        if args.only:
            wanted = set(args.only)
            plans = [plan for plan in plans if plan.row.operation_id in wanted]
            missing = wanted - {plan.row.operation_id for plan in plans}
            if missing:
                print("unknown --only ids: " + ", ".join(sorted(missing)))
        outcomes = run_plans(plans, secrets=_secrets(), workers=args.workers)
        counts = write_report(outcomes, args.out)
        print(f"wrote {Path(args.out) / 'COVERAGE.md'}")
        for status in ("fetched", "implemented_needs_key", "blocked_by_terms", "not_implementable", "fetch_failed"):
            print(f"{status} {counts.get(status, 0)}")
    return 0


def _secrets() -> list[str]:
    names = {"TELEGRAM_CHANNEL", "IOM_DTM_BASE_URL", "REDDIT_USER_AGENT", "AMADEUS_ACCESS_TOKEN", "COPERNICUS_ACCESS_TOKEN"}
    for spec in key_specs().values():
        for group in spec.groups:
            names.update(group)
    values = []
    for name in sorted(names):
        value = os.environ.get(name, "").strip()
        if value:
            values.append(value)
    return values
