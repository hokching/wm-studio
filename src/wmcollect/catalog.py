"""Load the WorldMonitor free-alternatives map."""

from __future__ import annotations

import csv
from pathlib import Path

from wmcollect.models import CatalogRow


def load_catalog(path: str | Path) -> list[CatalogRow]:
    rows: list[CatalogRow] = []
    with open(path, newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        required = {
            "service",
            "method",
            "path",
            "operation_id",
            "what_it_does",
            "alternative_name",
            "alternative_url",
            "access",
            "fit",
            "license_or_terms",
            "notes",
            "confidence",
        }
        missing = required - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"catalog is missing columns: {sorted(missing)}")
        for raw in reader:
            rows.append(
                CatalogRow(
                    service=raw["service"].strip(),
                    method=raw["method"].strip(),
                    path=raw["path"].strip(),
                    operation_id=raw["operation_id"].strip(),
                    what_it_does=raw["what_it_does"].strip(),
                    alternative_name=raw["alternative_name"].strip(),
                    alternative_url=raw["alternative_url"].strip(),
                    access=raw["access"].strip(),
                    fit=raw["fit"].strip(),
                    license_or_terms=raw["license_or_terms"].strip(),
                    notes=raw["notes"].strip(),
                    confidence=raw["confidence"].strip(),
                )
            )
    ids = [row.operation_id for row in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("catalog operation_id values are not unique")
    return rows
