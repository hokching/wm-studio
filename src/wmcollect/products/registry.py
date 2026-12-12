"""Handler registry. Importing this module registers all 88 operations."""

from __future__ import annotations

import inspect

from wmcollect.products.context import Context
from wmcollect.products.result import ProductResult

HANDLERS: dict = {}


def handler(name: str):
    def decorate(func):
        HANDLERS[name] = func
        return func

    return decorate


def dispatch(name: str, ctx: Context, request: dict | None = None, *, depth: int = 0) -> ProductResult:
    func = HANDLERS.get(name)
    if func is None:
        from wmcollect.products.result import ProductResult as Result
        from wmcollect.products.status import NOT_FINISHED

        return Result(
            operation_id=name,
            status=NOT_FINISHED,
            method="No handler is registered.",
            body={"error": "no_handler"},
            headline="no handler",
        )
    payload = request or {}
    if "depth" in inspect.signature(func).parameters:
        return func(ctx, payload, depth=depth)
    return func(ctx, payload)


def _load() -> None:
    # Imported for registration side effects.
    from wmcollect.products import ops_econ, ops_intel, ops_local, ops_market, ops_rest, ops_supply  # noqa: F401


_load()
