"""Store each fetch as its own run and call the collector that already exists.

Public-source operations go through ``wmcollect.runner.execute_plan``.
The 88 product-only operations go through ``wmcollect.products.run.run_products``.
Neither path is reimplemented here.
"""

from __future__ import annotations

import json
import os
import re
import tarfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse
from uuid import uuid4

from wmcollect.catalog import load_catalog
from wmcollect.classify import build_plans
from wmcollect.httpclient import HttpClient
from wmcollect.models import Outcome
from wmcollect.products.run import run_products
from wmcollect.runner import execute_plan, snapshot_document
from wmcollect.studio.files import locate
from wmcollect.studio.inventory import build_inventory
from wmcollect.studio.records import present_collector, present_document, present_product, product_note, summary
from wmcollect.studio.windows import HOST_WINDOWS, assess_selection, guard_seconds

_ARCHIVE_NAME = "full-retest-20261212-snapshots.tar.gz"
_OP_ID = re.compile(r"^[A-Za-z][A-Za-z0-9]+$")
_RUN_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,80}")


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


class CooldownBook:
    """Wall-clock last request per host, so a later run can see a window that is still open."""

    def __init__(self, path: Path, seed: dict[str, str] | None = None) -> None:
        self.path = Path(path)
        self._lock = threading.Lock()
        self._last: dict[str, str] = {}
        if self.path.is_file():
            try:
                loaded = json.loads(self.path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                loaded = {}
            if isinstance(loaded, dict):
                self._last.update({str(key): str(value) for key, value in loaded.items()})
        for host, stamp in (seed or {}).items():
            if stamp > self._last.get(host, ""):
                self._last[host] = stamp
        self._save()

    def snapshot(self) -> dict[str, str]:
        with self._lock:
            return dict(self._last)

    def remaining(self, host: str, spacing: float, now: datetime | None = None) -> float:
        from wmcollect.studio.windows import remaining_seconds

        moment = now or datetime.now(timezone.utc)
        with self._lock:
            return remaining_seconds(self._last.get(host), moment, spacing)

    def mark(self, host: str, when: str) -> None:
        if not host or not when:
            return
        with self._lock:
            if when > self._last.get(host, ""):
                self._last[host] = when
                self._save()

    def _save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self._last, indent=2, sort_keys=True), encoding="utf-8")


class PacedClient:
    """The collector's HTTP client, plus a wait when a saved window is still open.

    Spacing inside one process stays in ``HttpClient``. This wrapper does not
    change the user agent and does not send a request early.
    """

    def __init__(self, inner: HttpClient, book: CooldownBook) -> None:
        self.inner = inner
        self.book = book
        self._armed: set[str] = set()
        self._locks: dict[str, threading.Lock] = {}
        self._guard = threading.Lock()

    def fetch(self, call, secrets=None):
        host = urlparse(call.url).netloc
        self._honor(host)
        results = self.inner.fetch(call, secrets)
        stamped = host
        when = ""
        for result in results:
            candidate = urlparse(result.final_url or result.requested_url or "").netloc
            if candidate:
                stamped = candidate
            if result.retrieved_at and result.retrieved_at > when:
                when = result.retrieved_at
        self.book.mark(stamped or host, when or _now())
        return results

    def _honor(self, host: str) -> None:
        window = HOST_WINDOWS.get(host)
        if not window or not host:
            return
        with self._lock(host):
            if host in self._armed:
                return
            remaining = self.book.remaining(host, guard_seconds(window))
            if remaining > 0:
                time.sleep(remaining)
            self._armed.add(host)

    def _lock(self, host: str) -> threading.Lock:
        with self._guard:
            lock = self._locks.get(host)
            if lock is None:
                lock = threading.Lock()
                self._locks[host] = lock
            return lock


class Studio:
    def __init__(self, root: Path, work_dir: Path | None = None, env: dict | None = None) -> None:
        self.root = Path(root)
        self.work_dir = Path(work_dir) if work_dir is not None else self.root / "data" / "studio"
        self.runs_dir = self.work_dir / "runs"
        self.env = env if env is not None else os.environ
        catalog = self.root / "catalog" / "worldmonitor-free-alternatives.csv"
        self.rows = load_catalog(catalog)
        self.plans = build_plans(self.rows, self.env)
        self.by_id = {plan.row.operation_id: plan for plan in self.plans}
        self.book = CooldownBook(self.work_dir / "host-cooldowns.json", _seed_hosts(self.root / "coverage" / "snapshots"))
        self.client = PacedClient(HttpClient(), self.book)
        self._lock = threading.Lock()
        self.archive_status = self.import_december_archive()
        self.ensure_references()

    def inventory(self) -> dict:
        runs = self.list_runs()
        latest_records: dict[str, tuple[str, dict]] = {}
        latest_collector_run_id = ""
        latest_collector_at = ""
        products_run_id = ""
        for run in runs:
            run_id = run["id"]
            if run_id == "repo-products-2026-12-12":
                products_run_id = run_id
                continue
            if run.get("status") not in {"complete", "stored"}:
                continue
            if not latest_collector_run_id:
                latest_collector_run_id = run_id
                latest_collector_at = str(run.get("finished_at") or run.get("created_at") or "")
            for rec in self._records(run_id):
                op_id = str(rec.get("operation_id") or "")
                if not op_id or op_id in latest_records:
                    continue
                if rec.get("result_kind") == "products":
                    continue
                latest_records[op_id] = (run_id, rec)
        return build_inventory(
            self.root,
            self.plans,
            latest_records=latest_records,
            latest_collector_run_id=latest_collector_run_id,
            latest_collector_at=latest_collector_at,
            products_run_id=products_run_id,
        )

    def warnings_for(self, operation_ids: list[str], *, now: datetime | None = None) -> list[dict]:
        ids = self._check_ids(operation_ids)
        moment = now or datetime.now(timezone.utc)
        return assess_selection(self.by_id, ids, now=moment, last_seen=self.book.snapshot())

    def start(self, operation_ids: list[str]) -> dict:
        ids = self._check_ids(operation_ids)
        if not ids:
            raise ValueError("Select at least one operation.")
        warnings = self.warnings_for(ids)
        run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid4().hex[:6]
        manifest = {
            "id": run_id,
            "title": f"Fetch of {len(ids)} operation" + ("" if len(ids) == 1 else "s"),
            "created_at": _now(),
            "finished_at": "",
            "updated_at": _now(),
            "status": "running",
            "origin": "fetch",
            "note": (
                "Collector operations use wmcollect.runner.execute_plan. "
                "Product-only operations use wmcollect.products.run.run_products. "
                "WorldMonitor is not called."
            ),
            "warnings": warnings,
            "operation_ids": ids,
            "completed": 0,
            "total": len(ids),
            "error": "",
        }
        self._write_manifest(run_id, manifest)
        thread = threading.Thread(target=self._execute, args=(run_id, ids), name=f"studio-{run_id}", daemon=True)
        thread.start()
        return manifest

    def list_runs(self) -> list[dict]:
        if not self.runs_dir.is_dir():
            return []
        runs = []
        for path in self.runs_dir.iterdir():
            manifest_path = path / "manifest.json"
            if not manifest_path.is_file():
                continue
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            manifest["operation_count"] = self._count(manifest)
            runs.append({key: value for key, value in manifest.items() if key != "operation_ids"})
        runs.sort(key=lambda item: item.get("created_at") or "", reverse=True)
        return runs

    def run_detail(self, run_id: str) -> dict:
        manifest = self.manifest(run_id)
        return {"run": manifest, "operations": self.operation_summaries(run_id)}

    def operation(self, run_id: str, operation_id: str) -> dict:
        if not _OP_ID.match(operation_id):
            raise KeyError(operation_id)
        manifest = self.manifest(run_id)
        if manifest.get("origin") == "reference":
            path = self._resolve(manifest["source_dir"]) / f"{operation_id}.json"
            if not path.is_file():
                raise KeyError(operation_id)
            document = json.loads(path.read_text(encoding="utf-8"))
            return present_document(document, kind=manifest.get("result_kind") or "collector")
        path = self.runs_dir / run_id / "operations" / f"{operation_id}.json"
        if not path.is_file():
            raise KeyError(operation_id)
        return json.loads(path.read_text(encoding="utf-8"))

    def manifest(self, run_id: str) -> dict:
        _check_run_id(run_id)
        path = self.runs_dir / run_id / "manifest.json"
        if not path.is_file():
            raise KeyError(run_id)
        return json.loads(path.read_text(encoding="utf-8"))

    def operation_summaries(self, run_id: str) -> list[dict]:
        return [summary(record) for record in self._records(run_id)]

    def ensure_references(self) -> None:
        archive_present = bool(self.archive_status.get("present"))
        if archive_present:
            collector_note_text = (
                "Collector snapshots already in coverage/snapshots. retrieved_at is 10 December 2026, "
                "from the coverage report generated 2026-12-10T16:32:06Z. "
                "The 12 December retest is a separate run, retest-2026-12-12. These files were not relabeled."
            )
        else:
            collector_note_text = (
                "Collector snapshots already in coverage/snapshots. retrieved_at is 10 December 2026, "
                "from the coverage report generated 2026-12-10T16:32:06Z. "
                "full-retest-20261212-snapshots.tar.gz was not in uploads/ and is not in the repository, "
                "so this set is not a 12 December retest."
            )
        specs = [
            {
                "id": "repo-collector-2026-12-10",
                "title": "Repository collector snapshots",
                "created_at": "2026-12-10T16:32:06Z",
                "finished_at": "2026-12-10T16:32:06Z",
                "status": "stored",
                "origin": "reference",
                "result_kind": "collector",
                "source_dir": "coverage/snapshots",
                "note": collector_note_text,
                "warnings": [],
                "error": "",
            },
            {
                "id": "repo-products-2026-12-12",
                "title": "Repository local analogues",
                "created_at": "2026-12-12T05:23:26Z",
                "finished_at": "2026-12-12T05:23:26Z",
                "status": "stored",
                "origin": "reference",
                "result_kind": "products",
                "source_dir": "coverage/products",
                "note": (
                    "Local analogues generated 2026-12-12T05:23:26Z by wmcollect.products. "
                    "A status of implemented means the local handler ran. "
                    "It does not mean the body is a successful WorldMonitor product."
                ),
                "warnings": [],
                "error": "",
            },
        ]
        retest = self.root / "reference" / "snapshots-2026-12-12"
        if retest.is_dir() and any(retest.glob("*.json")):
            specs.append(
                {
                    "id": "retest-2026-12-12",
                    "title": "12 December 2026 snapshot archive",
                    "created_at": "2026-12-12T00:00:00Z",
                    "finished_at": "2026-12-12T00:00:00Z",
                    "status": "stored",
                    "origin": "reference",
                    "result_kind": "collector",
                    "source_dir": "reference/snapshots-2026-12-12",
                    "note": (
                        "JSON files from full-retest-20261212-snapshots.tar.gz. "
                        "Inside the files, 86 retrievals are 11 December 2026 and 31 are 12 December 2026. "
                        "This is not the 10 December set in coverage/snapshots."
                    ),
                    "warnings": [],
                    "error": "",
                }
            )
        for spec in specs:
            directory = self._resolve(spec["source_dir"])
            spec["total"] = len(list(directory.glob("*.json"))) if directory.is_dir() else 0
            spec["completed"] = spec["total"]
            spec["operation_ids"] = []
            self._write_manifest(spec["id"], spec)

    def import_december_archive(self) -> dict:
        path, source = locate(self.root, _ARCHIVE_NAME)
        status = {
            "filename": _ARCHIVE_NAME,
            "present": path is not None,
            "source": source,
            "imported_run": None,
            "json_files": 0,
            "detail": "",
        }
        committed = self.root / "reference" / "snapshots-2026-12-12"
        if committed.is_dir() and any(committed.glob("*.json")):
            count = len(list(committed.glob("*.json")))
            status["present"] = True
            status["source"] = "repository"
            status["imported_run"] = "retest-2026-12-12"
            status["json_files"] = count
            status["detail"] = (
                f"{count} JSON files from full-retest-20261212-snapshots.tar.gz are stored as run retest-2026-12-12. "
                "The 10 December snapshots in coverage/snapshots were left in place."
            )
            return status
        if path is None:
            status["detail"] = (
                "full-retest-20261212-snapshots.tar.gz was not in uploads/ and is not in the repository."
            )
            return status
        run_id = "retest-2026-12-12"
        dest = self.work_dir / "imports" / "2026-12-12"
        if not (self.runs_dir / run_id / "manifest.json").is_file():
            names = extract_json_archive(path, dest)
            status["json_files"] = len(names)
            if not names:
                status["detail"] = "The archive was found but contained no operation JSON files."
                return status
            manifest = {
                "id": run_id,
                "title": "12 December 2026 snapshot archive",
                "created_at": "2026-12-12T00:00:00Z",
                "finished_at": "2026-12-12T00:00:00Z",
                "status": "stored",
                "origin": "reference",
                "result_kind": _kind_of_directory(dest),
                "source_dir": str(dest),
                "note": (
                    f"Imported {len(names)} JSON files from {_ARCHIVE_NAME}. "
                    "Earlier repository snapshots were not overwritten."
                ),
                "warnings": [],
                "error": "",
                "total": len(names),
                "completed": len(names),
                "operation_ids": [],
            }
            self._write_manifest(run_id, manifest)
        else:
            status["json_files"] = len(list(dest.glob("*.json"))) if dest.is_dir() else 0
        status["imported_run"] = run_id
        status["detail"] = f"Imported from {source} into stored run {run_id}."
        return status

    def _execute(self, run_id: str, operation_ids: list[str]) -> None:
        collector_ids = [operation_id for operation_id in operation_ids if self.by_id[operation_id].disposition != "not_implementable"]
        product_ids = [operation_id for operation_id in operation_ids if self.by_id[operation_id].disposition == "not_implementable"]
        errors: list[str] = []
        futures = []
        with ThreadPoolExecutor(max_workers=2) as pool:
            if collector_ids:
                futures.append(pool.submit(self._run_collector, run_id, collector_ids))
            if product_ids:
                futures.append(pool.submit(self._run_products, run_id, product_ids))
            for future in as_completed(futures):
                try:
                    future.result()
                except Exception as exc:  # noqa: BLE001 - one path must not drop the other
                    errors.append(f"{type(exc).__name__}: {exc}")
        with self._lock:
            manifest = self.manifest(run_id)
            manifest["status"] = "failed" if errors else "complete"
            manifest["error"] = "; ".join(errors)
            manifest["finished_at"] = _now()
            manifest["updated_at"] = manifest["finished_at"]
            manifest["completed"] = len(list((self.runs_dir / run_id / "operations").glob("*.json")))
            self._write_manifest(run_id, manifest)

    def _run_collector(self, run_id: str, operation_ids: list[str]) -> None:
        from wmcollect.cli import _secrets

        secrets = _secrets()
        plans = [self.by_id[operation_id] for operation_id in operation_ids]
        workers = max(1, min(6, len(plans)))
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futures = {pool.submit(execute_plan, plan, self.client, secrets): plan for plan in plans}
            for future in as_completed(futures):
                plan = futures[future]
                try:
                    outcome = future.result()
                except Exception as exc:  # noqa: BLE001 - same boundary as run_plans
                    outcome = Outcome(
                        plan=plan,
                        status="fetch_failed",
                        error=f"{type(exc).__name__}: {exc}"[:400],
                        detail=plan.detail,
                    )
                self._write_operation(run_id, _from_outcome(outcome))

    def _run_products(self, run_id: str, operation_ids: list[str]) -> None:
        run_dir = self.runs_dir / run_id
        results = run_products(
            snapshot_dir=self.root / "coverage" / "snapshots",
            warehouse_path=run_dir / "warehouse.sqlite",
            out_dir=run_dir / "product-files",
            report_path=run_dir / "products-report.md",
            ai_config=self.root / "config" / "ai.example.json",
            env=dict(self.env),
            only=operation_ids,
        )
        returned = {result.operation_id for result in results}
        for result in results:
            path = run_dir / "product-files" / f"{result.operation_id}.json"
            if path.is_file():
                document = json.loads(path.read_text(encoding="utf-8"))
                record = present_product(document)
            else:
                record = present_product(result.envelope(_now()))
            self._write_operation(run_id, record)
        for operation_id in operation_ids:
            if operation_id not in returned:
                self._write_operation(
                    run_id,
                    {
                        "operation_id": operation_id,
                        "result_kind": "products",
                        "status": "not finished",
                        "status_note": product_note("not finished"),
                        "retrieved_at": _now(),
                        "http_statuses": [],
                        "source_name": "wmcollect.products",
                        "error": "the products module returned no result",
                        "detail": "",
                        "missing_keys": [],
                        "body": {"operation_id": operation_id, "local_analogue": True, "worldmonitor_product": False},
                    },
                )

    def _write_operation(self, run_id: str, record: dict) -> None:
        directory = self.runs_dir / run_id / "operations"
        directory.mkdir(parents=True, exist_ok=True)
        operation_id = record.get("operation_id") or "unknown"
        (directory / f"{operation_id}.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
        with self._lock:
            manifest = self.manifest(run_id)
            manifest["completed"] = len(list(directory.glob("*.json")))
            manifest["updated_at"] = _now()
            self._write_manifest(run_id, manifest)

    def _records(self, run_id: str) -> list[dict]:
        manifest = self.manifest(run_id)
        if manifest.get("origin") == "reference":
            directory = self._resolve(manifest.get("source_dir") or "")
            kind = manifest.get("result_kind") or "collector"
            records = []
            if directory.is_dir():
                for path in sorted(directory.glob("*.json")):
                    document = json.loads(path.read_text(encoding="utf-8"))
                    records.append(present_document(document, kind=kind))
            return records
        directory = self.runs_dir / run_id / "operations"
        if not directory.is_dir():
            return []
        records = []
        for path in sorted(directory.glob("*.json")):
            records.append(json.loads(path.read_text(encoding="utf-8")))
        return records

    def _count(self, manifest: dict) -> int:
        if manifest.get("origin") == "reference":
            directory = self._resolve(manifest.get("source_dir") or "")
            return len(list(directory.glob("*.json"))) if directory.is_dir() else 0
        directory = self.runs_dir / manifest["id"] / "operations"
        if directory.is_dir():
            return len(list(directory.glob("*.json")))
        return int(manifest.get("completed") or 0)

    def _resolve(self, source_dir: str) -> Path:
        path = Path(source_dir)
        if path.is_absolute():
            return path
        return self.root / path

    def _write_manifest(self, run_id: str, manifest: dict) -> None:
        _check_run_id(run_id)
        directory = self.runs_dir / run_id
        directory.mkdir(parents=True, exist_ok=True)
        target = directory / "manifest.json"
        temporary = directory / "manifest.json.tmp"
        temporary.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        temporary.replace(target)

    def _check_ids(self, operation_ids: list[str]) -> list[str]:
        if not isinstance(operation_ids, list):
            raise ValueError("operation_ids must be a list.")
        ordered: list[str] = []
        unknown: list[str] = []
        for operation_id in operation_ids:
            if not isinstance(operation_id, str) or not _OP_ID.match(operation_id):
                unknown.append(str(operation_id))
                continue
            if operation_id not in self.by_id:
                unknown.append(operation_id)
                continue
            if operation_id not in ordered:
                ordered.append(operation_id)
        if unknown:
            raise ValueError("Unknown operation ids: " + ", ".join(unknown))
        return ordered


def extract_json_archive(archive: Path, dest: Path) -> list[str]:
    dest.mkdir(parents=True, exist_ok=True)
    names: list[str] = []
    with tarfile.open(archive, "r:gz") as handle:
        members = [member for member in handle.getmembers() if member.isfile()]
        if len(members) > 5000:
            raise ValueError("archive has too many files")
        for member in members:
            base = Path(member.name).name
            if not base.endswith(".json") or base.startswith(".") or not _OP_ID.match(base[:-5]):
                continue
            extracted = handle.extractfile(member)
            if extracted is None:
                continue
            payload = extracted.read(20_000_001)
            if len(payload) > 20_000_000:
                continue
            (dest / base).write_bytes(payload)
            names.append(base)
    return names


def _kind_of_directory(dest: Path) -> str:
    for path in dest.glob("*.json"):
        try:
            document = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        if document.get("local_analogue") is True:
            return "products"
        return "collector"
    return "collector"


def _from_outcome(outcome: Outcome) -> dict:
    document = snapshot_document(outcome)
    if not document.get("retrieved_at"):
        document["retrieved_at"] = outcome.retrieved_at
    record = present_collector(document)
    if outcome.error and not record["error"]:
        record["error"] = outcome.error
    if outcome.detail:
        record["detail"] = outcome.detail
    record["missing_keys"] = list(outcome.plan.missing_keys)
    return record


def _seed_hosts(snapshot_dir: Path) -> dict[str, str]:
    latest: dict[str, str] = {}
    if not snapshot_dir.is_dir():
        return latest
    for path in snapshot_dir.glob("*.json"):
        try:
            document = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        for call in document.get("calls") or []:
            host = urlparse(call.get("final_url") or call.get("requested_url") or "").netloc
            stamp = call.get("retrieved_at") or ""
            if host and stamp > latest.get(host, ""):
                latest[host] = stamp
    return latest


def _check_run_id(run_id: str) -> None:
    if not isinstance(run_id, str) or not _RUN_ID.fullmatch(run_id) or ".." in run_id:
        raise KeyError(run_id)
