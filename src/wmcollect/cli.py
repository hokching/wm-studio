"""Command line entry point."""

from __future__ import annotations

import argparse
import os
import sys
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
    products = sub.add_parser(
        "products",
        help="Compute local analogues for the 88 product-only operations from stored snapshots.",
    )
    products.add_argument("--snapshots", default="coverage/snapshots")
    products.add_argument("--warehouse", default="data/products.sqlite")
    products.add_argument("--out", default="coverage/products")
    products.add_argument("--report", default="coverage/ANALOGUES.md")
    products.add_argument("--ai-config", default="config/ai.example.json")
    products.add_argument("--ai-provider", default=None)
    products.add_argument("--ai-model", default=None)
    products.add_argument("--ai-embedding-provider", default=None)
    products.add_argument("--ai-embedding-model", default=None)
    products.add_argument("--ai-base-url", default=None)
    products.add_argument("--ai-api-key-env", default=None)
    products.add_argument("--only", nargs="+", default=None)
    studio = sub.add_parser(
        "studio",
        help="Serve the snapshot studio on top of this collector.",
        description=(
            "Serves the snapshot studio. Loopback with no password stays open. "
            "Any other host requires WM_STUDIO_PASSWORD in the environment. "
            "The password is not a command-line flag."
        ),
    )
    studio.add_argument("--host", default="127.0.0.1")
    studio.add_argument("--port", type=int, default=43123)
    args = parser.parse_args(argv)
    if args.command == "studio":
        from wmcollect.studio.auth import PublicBindError
        from wmcollect.studio.server import serve

        try:
            serve(host=args.host, port=args.port)
        except PublicBindError as exc:
            print(str(exc), file=sys.stderr)
            return 2
        return 0
    if args.command == "products":
        from wmcollect.products.run import run_products, status_counts

        results = run_products(
            snapshot_dir=args.snapshots,
            warehouse_path=args.warehouse,
            out_dir=args.out,
            report_path=args.report,
            ai_config=args.ai_config,
            overrides={
                "provider": args.ai_provider,
                "model": args.ai_model,
                "embedding_provider": args.ai_embedding_provider,
                "embedding_model": args.ai_embedding_model,
                "base_url": args.ai_base_url,
                "api_key_env": args.ai_api_key_env,
            },
            only=args.only,
        )
        print(f"wrote {args.report}")
        for phrase, count in status_counts(results).items():
            if count:
                print(f"{phrase} {count}")
        return 0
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
