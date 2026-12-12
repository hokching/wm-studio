"""One analogue result. The schema-shaped payload is ``body``; the method is ours."""

from __future__ import annotations

from dataclasses import dataclass, field

from wmcollect.products.status import PHRASES


@dataclass
class ProductResult:
    operation_id: str
    status: str
    method: str
    body: dict
    limitation: str = ""
    headline: str = ""
    provider: str = ""
    model: str = ""
    inputs: list[str] = field(default_factory=list)

    def phrase(self) -> str:
        return PHRASES.get(self.status, self.status)

    def envelope(self, generated_at: str) -> dict:
        limitation = self.limitation.strip()
        prefix = "This is a local analogue computed by wmcollect.products. It is not a WorldMonitor score, brief, or index."
        if limitation:
            limitation = prefix + " " + limitation
        else:
            limitation = prefix
        return {
            "local_analogue": True,
            "worldmonitor_product": False,
            "operation_id": self.operation_id,
            "report_status": self.phrase(),
            "method": self.method,
            "limitation": limitation,
            "headline": self.headline,
            "provider": self.provider or None,
            "model": self.model or None,
            "inputs": self.inputs,
            "generated_at": generated_at,
            "result": self.body,
        }
