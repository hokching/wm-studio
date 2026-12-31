"""Operation-set profiles (all / fast / slow) based on measured collector durations.

Measured on GitHub Actions ubuntu-latest (run 52876916523, 2026-12-31 09:14 HKT):
- ``fast`` excludes the 23 operations that exceeded 10s (GDELT DOC 2.0 rate-limited
  queue, BIS/ECB/IMF retry-heavy endpoints, and 5 slow upstream feeds), cutting a
  full GitHub Actions fetch from ~21 minutes to ~1-2 minutes while refreshing
  ~141 fast operations (median 0.40s).
- ``slow`` runs only those 23 slow operations (~18-20 minutes).
- ``all`` runs every operation in the catalog (~21 minutes).
"""

from __future__ import annotations

from collections.abc import Sequence

from wmcollect.models import Plan

OP_SET_CHOICES: tuple[str, ...] = ("all", "fast", "slow")

# Operations that measured >= 10s wall-clock (including host rate-limit waits/retries)
# in live-20261231-0134 (GitHub Actions run 52876916523).
SLOW_OPS: frozenset[str] = frozenset(
    {
        # GDELT DOC 2.0 strict per-host 5s spacing + 429 backoff (59s - 892s)
        "SearchHeadlineArchive",
        "SearchHeadlines",
        "SearchClaimHeadlines",
        "ListPositiveGeoEvents",
        "ListNewsPool",
        "ListMediaPerspective",
        "ListCountryHeadlines",
        "SearchGdeltDocuments",
        "GetPizzintStatus",
        "GetGdeltTopicTimeline",
        # BIS / ECB / IMF retry-heavy endpoints on cloud runner IPs (44s - 173s)
        "GetCapitalFlows",
        "GetCountryPortActivity",
        "GetBisPolicyRates",
        "GetEuYieldCurve",
        "GetBisExchangeRates",
        "GetEuFsi",
        "GetEcbFxRates",
        "GetBisCredit",
        # Other slow upstream endpoints (10s - 86s)
        "GetGovernmentYieldCurve",
        "GetCableHealth",
        "GetBilateralTariff",
        "GetDemographicsCapability",
        "GetEnergyCapacity",
    }
)


def filter_plans_by_op_set(plans: Sequence[Plan], op_set: str) -> list[Plan]:
    """Filter collector plans by ``all``, ``fast``, or ``slow``."""
    mode = (op_set or "all").strip().lower()
    if mode == "all":
        return list(plans)
    if mode == "fast":
        return [plan for plan in plans if plan.row.operation_id not in SLOW_OPS]
    if mode == "slow":
        return [plan for plan in plans if plan.row.operation_id in SLOW_OPS]
    raise ValueError(f"Unknown op_set {op_set!r}; expected one of {', '.join(OP_SET_CHOICES)}")
