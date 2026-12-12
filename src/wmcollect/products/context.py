"""Shared inputs for one products run."""

from __future__ import annotations

from dataclasses import dataclass

from wmcollect.products.ai import AIClient
from wmcollect.products.snapshots import IngestSummary
from wmcollect.products.store import Store


@dataclass
class Context:
    store: Store
    snapshots: dict
    ai: AIClient
    now: str
    ingested: IngestSummary

    @property
    def day(self) -> str:
        return self.now[:10]
