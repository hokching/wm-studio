"""SQLite warehouse shared by the 88 local analogues.

Snapshots are ingested into observations, events, and prices. Later product
runs read that history. AI rows record the provider and model that produced
them. This file is not used by the fetch path.
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any


class Store:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        if self.path.parent and not self.path.parent.exists():
            self.path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.path)
        self.conn.row_factory = sqlite3.Row
        self._init()

    def close(self) -> None:
        self.conn.close()

    def _init(self) -> None:
        self.conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS observations (
                series_id TEXT NOT NULL,
                entity TEXT NOT NULL DEFAULT '',
                observed_on TEXT NOT NULL,
                value REAL NOT NULL,
                source TEXT NOT NULL,
                PRIMARY KEY (series_id, entity, observed_on, source)
            );
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY,
                domain TEXT NOT NULL,
                country TEXT NOT NULL DEFAULT '',
                title TEXT NOT NULL,
                summary TEXT NOT NULL DEFAULT '',
                url TEXT NOT NULL DEFAULT '',
                occurred_at TEXT NOT NULL DEFAULT '',
                source TEXT NOT NULL DEFAULT '',
                category TEXT NOT NULL DEFAULT '',
                embedding TEXT,
                embedding_provider TEXT,
                embedding_model TEXT,
                UNIQUE (domain, url, title, occurred_at)
            );
            CREATE TABLE IF NOT EXISTS ai_results (
                cache_key TEXT PRIMARY KEY,
                operation TEXT NOT NULL,
                provider TEXT NOT NULL,
                model TEXT NOT NULL,
                created_at TEXT NOT NULL,
                output_json TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS companies (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                ticker TEXT NOT NULL DEFAULT '',
                cik TEXT NOT NULL DEFAULT '',
                lifecycle TEXT NOT NULL,
                notes TEXT NOT NULL DEFAULT '',
                coverage TEXT NOT NULL DEFAULT 'none',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS company_impacts (
                id TEXT PRIMARY KEY,
                company_id TEXT NOT NULL,
                title TEXT NOT NULL,
                direction TEXT NOT NULL,
                confidence REAL,
                lifecycle TEXT NOT NULL,
                evidence_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS company_changes (
                id INTEGER PRIMARY KEY,
                impact_id TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS meta (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS feedback (
                id TEXT PRIMARY KEY,
                payload_json TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS error_reports (
                id TEXT PRIMARY KEY,
                story_id TEXT NOT NULL DEFAULT '',
                url TEXT NOT NULL DEFAULT '',
                message TEXT NOT NULL,
                contact TEXT NOT NULL DEFAULT '',
                status TEXT NOT NULL,
                public_note TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL,
                reviewed_at TEXT NOT NULL DEFAULT ''
            );
            CREATE TABLE IF NOT EXISTS webhooks (
                id TEXT PRIMARY KEY,
                callback_url TEXT NOT NULL,
                event_type TEXT NOT NULL,
                secret TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS webhook_outbox (
                id INTEGER PRIMARY KEY,
                webhook_id TEXT NOT NULL,
                payload_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY,
                dedupe_key TEXT NOT NULL UNIQUE,
                title TEXT NOT NULL,
                link TEXT NOT NULL DEFAULT '',
                source TEXT NOT NULL,
                sent_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS forecasts (
                id TEXT PRIMARY KEY,
                domain TEXT NOT NULL,
                region TEXT NOT NULL DEFAULT '',
                title TEXT NOT NULL,
                probability REAL,
                url TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL,
                resolved INTEGER NOT NULL DEFAULT 0,
                outcome REAL
            );
            CREATE TABLE IF NOT EXISTS simulations (
                run_id TEXT PRIMARY KEY,
                package_json TEXT NOT NULL,
                outcome_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS stock_analysis (
                id TEXT PRIMARY KEY,
                symbol TEXT NOT NULL,
                provider TEXT NOT NULL DEFAULT '',
                model TEXT NOT NULL DEFAULT '',
                payload_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS stock_backtests (
                id TEXT PRIMARY KEY,
                symbol TEXT NOT NULL,
                window_days INTEGER NOT NULL,
                payload_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS prices (
                symbol TEXT NOT NULL,
                observed_on TEXT NOT NULL,
                close REAL NOT NULL,
                source TEXT NOT NULL,
                PRIMARY KEY (symbol, observed_on, source)
            );
            CREATE TABLE IF NOT EXISTS premiums (
                metal TEXT NOT NULL,
                observed_on TEXT NOT NULL,
                premium REAL NOT NULL,
                source TEXT NOT NULL,
                PRIMARY KEY (metal, observed_on, source)
            );
            CREATE TABLE IF NOT EXISTS scenario_jobs (
                job_id TEXT PRIMARY KEY,
                scenario_id TEXT NOT NULL,
                status TEXT NOT NULL,
                result_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS country_history (
                country TEXT NOT NULL,
                observed_on TEXT NOT NULL,
                cii REAL,
                resilience REAL,
                signals_json TEXT NOT NULL,
                PRIMARY KEY (country, observed_on)
            );
            CREATE TABLE IF NOT EXISTS regime_labels (
                region_id TEXT NOT NULL,
                observed_on TEXT NOT NULL,
                label TEXT NOT NULL,
                PRIMARY KEY (region_id, observed_on)
            );
            CREATE TABLE IF NOT EXISTS regime_transitions (
                id INTEGER PRIMARY KEY,
                region_id TEXT NOT NULL,
                previous_label TEXT NOT NULL,
                label TEXT NOT NULL,
                transitioned_at TEXT NOT NULL,
                driver TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS story_labels (
                title_key TEXT PRIMARY KEY,
                label TEXT NOT NULL,
                publishers TEXT NOT NULL,
                title TEXT NOT NULL,
                url TEXT NOT NULL DEFAULT ''
            );
            CREATE TABLE IF NOT EXISTS label_changes (
                id INTEGER PRIMARY KEY,
                title_key TEXT NOT NULL,
                title TEXT NOT NULL,
                url TEXT NOT NULL DEFAULT '',
                previous TEXT NOT NULL,
                next TEXT NOT NULL,
                previous_publishers TEXT NOT NULL,
                next_publishers TEXT NOT NULL,
                changed_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS baselines (
                signal_type TEXT NOT NULL,
                region TEXT NOT NULL DEFAULT '',
                observed_on TEXT NOT NULL,
                weekday INTEGER NOT NULL,
                value REAL NOT NULL,
                PRIMARY KEY (signal_type, region, observed_on)
            );
            """
        )
        self.conn.commit()

    def add_observation(self, series_id: str, observed_on: str, value: float, source: str, entity: str = "") -> None:
        self.conn.execute(
            """
            INSERT INTO observations (series_id, entity, observed_on, value, source)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT (series_id, entity, observed_on, source) DO UPDATE SET value = excluded.value
            """,
            (series_id, entity, observed_on, float(value), source),
        )

    def observations(self, series_id: str, entity: str = "") -> list[tuple[str, float]]:
        rows = self.conn.execute(
            """
            SELECT observed_on, value FROM observations
            WHERE series_id = ? AND entity = ?
            ORDER BY observed_on
            """,
            (series_id, entity),
        ).fetchall()
        return [(row["observed_on"], row["value"]) for row in rows]

    def latest_value(self, series_id: str, entity: str = "") -> float | None:
        points = self.observations(series_id, entity)
        if not points:
            return None
        return points[-1][1]

    def commit(self) -> None:
        self.conn.commit()

    def add_event(
        self,
        *,
        domain: str,
        title: str,
        occurred_at: str = "",
        country: str = "",
        summary: str = "",
        url: str = "",
        source: str = "",
        category: str = "",
    ) -> None:
        self.conn.execute(
            """
            INSERT OR IGNORE INTO events
            (domain, country, title, summary, url, occurred_at, source, category)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (domain, country, title, summary, url, occurred_at, source, category),
        )

    def list_events(self, *, domain: str = "", country: str = "", limit: int = 100) -> list[sqlite3.Row]:
        clauses = []
        args: list[Any] = []
        if domain:
            clauses.append("domain = ?")
            args.append(domain)
        if country:
            clauses.append("country = ?")
            args.append(country)
        where = (" WHERE " + " AND ".join(clauses)) if clauses else ""
        args.append(limit)
        return list(
            self.conn.execute(
                f"SELECT * FROM events{where} ORDER BY occurred_at DESC, id DESC LIMIT ?",
                args,
            )
        )

    def events_for_embedding(self, limit: int = 200) -> list[sqlite3.Row]:
        return list(
            self.conn.execute(
                "SELECT * FROM events WHERE embedding IS NULL ORDER BY id LIMIT ?",
                (limit,),
            )
        )

    def set_embedding(self, event_id: int, vector: list[float], provider: str, model: str) -> None:
        self.conn.execute(
            """
            UPDATE events SET embedding = ?, embedding_provider = ?, embedding_model = ?
            WHERE id = ?
            """,
            (json.dumps(vector), provider, model, event_id),
        )

    def embedded_events(self) -> list[sqlite3.Row]:
        return list(self.conn.execute("SELECT * FROM events WHERE embedding IS NOT NULL"))

    def save_ai(self, cache_key: str, operation: str, provider: str, model: str, created_at: str, output: dict) -> None:
        self.conn.execute(
            """
            INSERT INTO ai_results (cache_key, operation, provider, model, created_at, output_json)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT (cache_key) DO UPDATE SET
                provider = excluded.provider,
                model = excluded.model,
                created_at = excluded.created_at,
                output_json = excluded.output_json
            """,
            (cache_key, operation, provider, model, created_at, json.dumps(output)),
        )

    def get_ai(self, cache_key: str) -> dict | None:
        row = self.conn.execute("SELECT * FROM ai_results WHERE cache_key = ?", (cache_key,)).fetchone()
        if row is None:
            return None
        return {
            "cache_key": row["cache_key"],
            "operation": row["operation"],
            "provider": row["provider"],
            "model": row["model"],
            "created_at": row["created_at"],
            "output": json.loads(row["output_json"]),
        }

    def meta_get(self, key: str, default: str = "") -> str:
        row = self.conn.execute("SELECT value FROM meta WHERE key = ?", (key,)).fetchone()
        return row["value"] if row else default

    def meta_set(self, key: str, value: str) -> None:
        self.conn.execute(
            "INSERT INTO meta (key, value) VALUES (?, ?) ON CONFLICT (key) DO UPDATE SET value = excluded.value",
            (key, value),
        )

    def next_id(self, prefix: str) -> str:
        current = int(self.meta_get(f"seq:{prefix}", "0")) + 1
        self.meta_set(f"seq:{prefix}", str(current))
        return f"{prefix}_{current}"

    def add_price(self, symbol: str, observed_on: str, close: float, source: str = "fixture") -> None:
        self.conn.execute(
            """
            INSERT INTO prices (symbol, observed_on, close, source)
            VALUES (?, ?, ?, ?)
            ON CONFLICT (symbol, observed_on, source) DO UPDATE SET close = excluded.close
            """,
            (symbol.upper(), observed_on, float(close), source),
        )

    def prices(self, symbol: str) -> list[tuple[str, float]]:
        rows = self.conn.execute(
            "SELECT observed_on, close FROM prices WHERE symbol = ? ORDER BY observed_on",
            (symbol.upper(),),
        ).fetchall()
        return [(row["observed_on"], row["close"]) for row in rows]

    def price_symbols(self) -> list[str]:
        return [row["symbol"] for row in self.conn.execute("SELECT DISTINCT symbol FROM prices ORDER BY symbol")]

    def add_premium(self, metal: str, observed_on: str, premium: float, source: str = "fixture") -> None:
        self.conn.execute(
            """
            INSERT INTO premiums (metal, observed_on, premium, source)
            VALUES (?, ?, ?, ?)
            ON CONFLICT (metal, observed_on, source) DO UPDATE SET premium = excluded.premium
            """,
            (metal.lower(), observed_on, float(premium), source),
        )

    def premiums(self, metal: str) -> list[tuple[str, float]]:
        rows = self.conn.execute(
            "SELECT observed_on, premium FROM premiums WHERE metal = ? ORDER BY observed_on",
            (metal.lower(),),
        ).fetchall()
        return [(row["observed_on"], row["premium"]) for row in rows]

    def upsert_company(self, row: dict) -> None:
        self.conn.execute(
            """
            INSERT INTO companies (id, name, ticker, cik, lifecycle, notes, coverage, created_at, updated_at)
            VALUES (:id, :name, :ticker, :cik, :lifecycle, :notes, :coverage, :created_at, :updated_at)
            ON CONFLICT (id) DO UPDATE SET
                name = excluded.name,
                ticker = excluded.ticker,
                cik = excluded.cik,
                lifecycle = excluded.lifecycle,
                notes = excluded.notes,
                coverage = excluded.coverage,
                updated_at = excluded.updated_at
            """,
            row,
        )

    def company(self, company_id: str) -> sqlite3.Row | None:
        return self.conn.execute("SELECT * FROM companies WHERE id = ?", (company_id,)).fetchone()

    def companies(self, lifecycle: str = "") -> list[sqlite3.Row]:
        if lifecycle:
            return list(self.conn.execute("SELECT * FROM companies WHERE lifecycle = ? ORDER BY name", (lifecycle,)))
        return list(self.conn.execute("SELECT * FROM companies WHERE lifecycle != 'removed' ORDER BY name"))

    def add_impact(self, row: dict) -> None:
        if self.impact(row["id"]) is not None:
            return
        self.conn.execute(
            """
            INSERT INTO company_impacts
            (id, company_id, title, direction, confidence, lifecycle, evidence_json, created_at)
            VALUES (:id, :company_id, :title, :direction, :confidence, :lifecycle, :evidence_json, :created_at)
            """,
            row,
        )
        self.conn.execute(
            "INSERT INTO company_changes (impact_id, created_at) VALUES (?, ?)",
            (row["id"], row["created_at"]),
        )

    def impacts(self, company_id: str = "") -> list[sqlite3.Row]:
        if company_id:
            return list(
                self.conn.execute(
                    "SELECT * FROM company_impacts WHERE company_id = ? ORDER BY created_at DESC",
                    (company_id,),
                )
            )
        return list(self.conn.execute("SELECT * FROM company_impacts ORDER BY created_at DESC"))

    def impact(self, impact_id: str) -> sqlite3.Row | None:
        return self.conn.execute("SELECT * FROM company_impacts WHERE id = ?", (impact_id,)).fetchone()

    def changes_after(self, cursor: int) -> list[sqlite3.Row]:
        return list(self.conn.execute("SELECT * FROM company_changes WHERE id > ? ORDER BY id", (cursor,)))

    def add_feedback(self, row: dict) -> None:
        self.conn.execute(
            "INSERT INTO feedback (id, payload_json, status, created_at) VALUES (:id, :payload_json, :status, :created_at)",
            row,
        )

    def add_error_report(self, row: dict) -> None:
        self.conn.execute(
            """
            INSERT INTO error_reports
            (id, story_id, url, message, contact, status, public_note, created_at, reviewed_at)
            VALUES (:id, :story_id, :url, :message, :contact, :status, :public_note, :created_at, :reviewed_at)
            """,
            row,
        )

    def error_reports(self, status: str = "") -> list[sqlite3.Row]:
        if status:
            return list(self.conn.execute("SELECT * FROM error_reports WHERE status = ? ORDER BY created_at", (status,)))
        return list(self.conn.execute("SELECT * FROM error_reports ORDER BY created_at"))

    def error_report(self, report_id: str) -> sqlite3.Row | None:
        return self.conn.execute("SELECT * FROM error_reports WHERE id = ?", (report_id,)).fetchone()

    def update_error_report(self, report_id: str, status: str, public_note: str, reviewed_at: str) -> None:
        self.conn.execute(
            "UPDATE error_reports SET status = ?, public_note = ?, reviewed_at = ? WHERE id = ?",
            (status, public_note, reviewed_at, report_id),
        )

    def add_webhook(self, row: dict) -> None:
        self.conn.execute(
            "INSERT INTO webhooks (id, callback_url, event_type, secret, created_at) VALUES (:id, :callback_url, :event_type, :secret, :created_at)",
            row,
        )

    def webhooks(self) -> list[sqlite3.Row]:
        return list(self.conn.execute("SELECT id, callback_url, event_type, created_at FROM webhooks ORDER BY created_at"))

    def add_alert(self, dedupe_key: str, title: str, source: str, sent_at: str, link: str = "") -> None:
        self.conn.execute(
            """
            INSERT OR IGNORE INTO alerts (dedupe_key, title, link, source, sent_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (dedupe_key, title, link, source, sent_at),
        )

    def alerts(self) -> list[sqlite3.Row]:
        return list(self.conn.execute("SELECT * FROM alerts ORDER BY sent_at DESC"))

    def add_forecast(self, row: dict) -> None:
        self.conn.execute(
            """
            INSERT OR REPLACE INTO forecasts
            (id, domain, region, title, probability, url, created_at, resolved, outcome)
            VALUES (:id, :domain, :region, :title, :probability, :url, :created_at, :resolved, :outcome)
            """,
            row,
        )

    def forecasts(self) -> list[sqlite3.Row]:
        return list(self.conn.execute("SELECT * FROM forecasts ORDER BY created_at DESC"))

    def save_simulation(self, run_id: str, package: dict, outcome: dict, created_at: str) -> None:
        self.conn.execute(
            """
            INSERT OR REPLACE INTO simulations (run_id, package_json, outcome_json, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (run_id, json.dumps(package), json.dumps(outcome), created_at),
        )

    def simulation(self, run_id: str = "") -> sqlite3.Row | None:
        if run_id:
            return self.conn.execute("SELECT * FROM simulations WHERE run_id = ?", (run_id,)).fetchone()
        return self.conn.execute("SELECT * FROM simulations ORDER BY created_at DESC LIMIT 1").fetchone()

    def save_stock_analysis(self, row: dict) -> None:
        self.conn.execute(
            """
            INSERT INTO stock_analysis (id, symbol, provider, model, payload_json, created_at)
            VALUES (:id, :symbol, :provider, :model, :payload_json, :created_at)
            """,
            row,
        )

    def stock_analyses(self, symbol: str = "") -> list[sqlite3.Row]:
        if symbol:
            return list(
                self.conn.execute(
                    "SELECT * FROM stock_analysis WHERE symbol = ? ORDER BY created_at DESC",
                    (symbol.upper(),),
                )
            )
        return list(self.conn.execute("SELECT * FROM stock_analysis ORDER BY created_at DESC"))

    def save_backtest(self, row: dict) -> None:
        self.conn.execute(
            """
            INSERT INTO stock_backtests (id, symbol, window_days, payload_json, created_at)
            VALUES (:id, :symbol, :window_days, :payload_json, :created_at)
            """,
            row,
        )

    def backtests(self, symbol: str = "", window_days: int | None = None) -> list[sqlite3.Row]:
        clauses = []
        args: list[Any] = []
        if symbol:
            clauses.append("symbol = ?")
            args.append(symbol.upper())
        if window_days:
            clauses.append("window_days = ?")
            args.append(window_days)
        where = (" WHERE " + " AND ".join(clauses)) if clauses else ""
        return list(self.conn.execute(f"SELECT * FROM stock_backtests{where} ORDER BY created_at DESC", args))

    def save_job(self, job_id: str, scenario_id: str, status: str, result: dict, created_at: str) -> None:
        self.conn.execute(
            """
            INSERT OR REPLACE INTO scenario_jobs (job_id, scenario_id, status, result_json, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (job_id, scenario_id, status, json.dumps(result), created_at),
        )

    def job(self, job_id: str) -> sqlite3.Row | None:
        return self.conn.execute("SELECT * FROM scenario_jobs WHERE job_id = ?", (job_id,)).fetchone()

    def save_country_point(self, country: str, observed_on: str, cii: float | None, resilience: float | None, signals: dict) -> None:
        self.conn.execute(
            """
            INSERT INTO country_history (country, observed_on, cii, resilience, signals_json)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT (country, observed_on) DO UPDATE SET
                cii = excluded.cii,
                resilience = excluded.resilience,
                signals_json = excluded.signals_json
            """,
            (country.upper(), observed_on, cii, resilience, json.dumps(signals)),
        )

    def country_points(self, country: str) -> list[sqlite3.Row]:
        return list(
            self.conn.execute(
                "SELECT * FROM country_history WHERE country = ? ORDER BY observed_on",
                (country.upper(),),
            )
        )

    def record_regime(self, region_id: str, observed_on: str, label: str, driver: str) -> None:
        previous = self.conn.execute(
            "SELECT label FROM regime_labels WHERE region_id = ? ORDER BY observed_on DESC LIMIT 1",
            (region_id,),
        ).fetchone()
        self.conn.execute(
            """
            INSERT INTO regime_labels (region_id, observed_on, label)
            VALUES (?, ?, ?)
            ON CONFLICT (region_id, observed_on) DO UPDATE SET label = excluded.label
            """,
            (region_id, observed_on, label),
        )
        if previous and previous["label"] != label:
            self.conn.execute(
                """
                INSERT INTO regime_transitions (region_id, previous_label, label, transitioned_at, driver)
                VALUES (?, ?, ?, ?, ?)
                """,
                (region_id, previous["label"], label, observed_on, driver),
            )

    def regime_transitions(self, region_id: str = "") -> list[sqlite3.Row]:
        if region_id:
            return list(
                self.conn.execute(
                    "SELECT * FROM regime_transitions WHERE region_id = ? ORDER BY transitioned_at DESC",
                    (region_id,),
                )
            )
        return list(self.conn.execute("SELECT * FROM regime_transitions ORDER BY transitioned_at DESC"))

    def remember_story(self, title_key: str, label: str, publishers: list[str], title: str, url: str, changed_at: str) -> None:
        current = self.conn.execute("SELECT * FROM story_labels WHERE title_key = ?", (title_key,)).fetchone()
        encoded = json.dumps(publishers)
        if current and current["label"] != label:
            self.conn.execute(
                """
                INSERT INTO label_changes
                (title_key, title, url, previous, next, previous_publishers, next_publishers, changed_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (title_key, title, url, current["label"], label, current["publishers"], encoded, changed_at),
            )
        self.conn.execute(
            """
            INSERT INTO story_labels (title_key, label, publishers, title, url)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT (title_key) DO UPDATE SET
                label = excluded.label,
                publishers = excluded.publishers,
                title = excluded.title,
                url = excluded.url
            """,
            (title_key, label, encoded, title, url),
        )

    def label_changes(self) -> list[sqlite3.Row]:
        return list(self.conn.execute("SELECT * FROM label_changes ORDER BY changed_at DESC"))

    def label_counts(self) -> dict[str, int]:
        rows = self.conn.execute("SELECT label, COUNT(*) AS n FROM story_labels GROUP BY label").fetchall()
        return {row["label"]: row["n"] for row in rows}

    def add_baseline(self, signal_type: str, observed_on: str, weekday: int, value: float, region: str = "") -> None:
        self.conn.execute(
            """
            INSERT INTO baselines (signal_type, region, observed_on, weekday, value)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT (signal_type, region, observed_on) DO UPDATE SET value = excluded.value, weekday = excluded.weekday
            """,
            (signal_type, region, observed_on, weekday, float(value)),
        )

    def baselines(self, signal_type: str, region: str = "") -> list[tuple[str, int, float]]:
        rows = self.conn.execute(
            """
            SELECT observed_on, weekday, value FROM baselines
            WHERE signal_type = ? AND region = ?
            ORDER BY observed_on
            """,
            (signal_type, region),
        ).fetchall()
        return [(row["observed_on"], row["weekday"], row["value"]) for row in rows]
