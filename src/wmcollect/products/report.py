"""Markdown report for the 88 local analogues."""

from __future__ import annotations

from collections import defaultdict

from wmcollect.products.result import ProductResult
from wmcollect.products.status import PHRASES


def write_analogue_report(results: list[ProductResult], generated_at: str) -> str:
    by_phrase: dict[str, list[ProductResult]] = defaultdict(list)
    for result in results:
        by_phrase[result.phrase()].append(result)
    lines = [
        "# Local analogues for 88 product-only operations",
        "",
        f"Generated {generated_at}.",
        "",
        "Branch: `cursor/local-product-analogues-565e`.",
        "",
        "Module: `wmcollect.products` (`src/wmcollect/products`).",
        "",
        "These operations are not part of `wmcollect run`. The fetch command still records them as `not_implementable` and does not call this module. Run the analogues separately:",
        "",
        "```bash",
        "PYTHONPATH=src python3 -m wmcollect products",
        "```",
        "",
        "That command reads `coverage/snapshots`, updates `data/products.sqlite`, and writes this report plus one JSON envelope per operation under `coverage/products/`.",
        "",
        "WorldMonitor's API is not called. Scores, briefs, and indexes in the envelopes are this collector's formulas. Each envelope sets `local_analogue` true and `worldmonitor_product` false. The 51 operations reported as implemented are classified in `coverage/IMPLEMENTED-51.md`.",
        "",
        "AI provider, model, embedding provider, embedding model, base URL, and the API-key environment-variable name are read from `config/ai.example.json` (or `--ai-config`), then overridden by `WM_AI_PROVIDER`, `WM_AI_MODEL`, `WM_AI_EMBEDDING_PROVIDER`, `WM_AI_EMBEDDING_MODEL`, `WM_AI_BASE_URL`, `WM_AI_API_KEY_ENV`, `WM_AI_EMBEDDING_BASE_URL`, and `WM_AI_EMBEDDING_API_KEY_ENV`, then by the matching `--ai-*` flags. No model is hardcoded. If chat or embeddings are not configured, those operations return `needs_ai_config` and do not invent model text. Stored AI rows keep the provider and model that produced them.",
        "",
        "OpenAI-compatible base URLs cover OpenRouter, OpenAI, and Ollama. `gemini` and `anthropic` are direct adapters. Anthropic is chat-only; embeddings need `openai-compatible` or `gemini`. The `fake` provider is for tests.",
        "",
        "## Status counts",
        "",
        "| Status | Operations |",
        "|---|---:|",
    ]
    for phrase in PHRASES.values():
        lines.append(f"| {phrase} | {len(by_phrase.get(phrase, []))} |")
    other = [result for result in results if result.phrase() not in PHRASES.values()]
    if other:
        lines.append(f"| other | {len(other)} |")
    lines.append("")
    lines.append(f"Operations: **{len(results)}**.")
    lines.append("")
    for phrase in list(PHRASES.values()):
        rows = by_phrase.get(phrase) or []
        if not rows:
            continue
        lines.append(f"## {phrase}")
        lines.append("")
        for result in sorted(rows, key=lambda item: item.operation_id):
            lines.append(f"### `{result.operation_id}`")
            lines.append("")
            lines.append(result.headline or "No headline.")
            lines.append("")
            lines.append(result.method)
            lines.append("")
            if result.limitation:
                lines.append(result.limitation)
                lines.append("")
            if result.provider or result.model:
                lines.append(f"Provider `{result.provider}` model `{result.model}`.")
                lines.append("")
    return "\n".join(lines)
