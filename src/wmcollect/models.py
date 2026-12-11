"""Shared records for catalog rows, HTTP calls, and coverage results."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class CatalogRow:
    service: str
    method: str
    path: str
    operation_id: str
    what_it_does: str
    alternative_name: str
    alternative_url: str
    access: str
    fit: str
    license_or_terms: str
    notes: str
    confidence: str

    @property
    def usable(self) -> bool:
        return self.access != "none" and self.fit != "product_only"


@dataclass
class Call:
    method: str
    url: str
    label: str
    params: dict[str, str] | None = None
    headers: dict[str, str] | None = None
    body: bytes | None = None
    content_type: str | None = None
    follow_data_link: bool = False
    check_robots: bool = False
    max_bytes: int = 400_000
    timeout: float = 25.0
    note: str = ""
    expand: str | None = None
    # Tried, in order, only when this call does not succeed.
    fallbacks: tuple[Call, ...] = ()


@dataclass
class CallResult:
    label: str
    requested_url: str
    final_url: str
    status: int | None
    content_type: str
    nbytes: int
    truncated: bool
    content_kind: str
    sample: Any
    ok: bool
    error: str | None
    retrieved_at: str
    robots: str
    shared: bool = False
    note: str = ""


@dataclass
class Plan:
    row: CatalogRow
    disposition: str
    calls: list[Call] = field(default_factory=list)
    env_vars: list[str] = field(default_factory=list)
    signup_url: str = ""
    signup_note: str = ""
    detail: str = ""
    proxy_links: list[dict[str, str]] = field(default_factory=list)
    missing_keys: list[str] = field(default_factory=list)


@dataclass
class Outcome:
    plan: Plan
    status: str
    results: list[CallResult] = field(default_factory=list)
    content_kind: str = ""
    error: str = ""
    retrieved_at: str = ""
    snapshot_path: str = ""
    detail: str = ""
