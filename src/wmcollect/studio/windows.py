"""Known per-source spacing. Warnings name the source, the operations, and the window.

Durations come from the collector: host spacing in ``httpclient.HOST_DELAY``, the
GDELT and Nominatim sentences on the calls, and the ECB security-check note in
the README. Nothing here shortens a wait or changes the user agent.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from urllib.parse import urlparse

from wmcollect.httpclient import HOST_DELAY


@dataclass(frozen=True)
class HostWindow:
    host: str
    source: str
    enforced_seconds: float
    stated_seconds: float | None
    stated: str
    extra: str = ""
    # A single call still produces a warning. Used when the control is not a
    # simple spacing rule, such as the ECB security check.
    warn_even_for_one: bool = False


def _delay(host: str) -> float:
    return float(HOST_DELAY[host])


HOST_WINDOWS: dict[str, HostWindow] = {
    "api.gdeltproject.org": HostWindow(
        host="api.gdeltproject.org",
        source="GDELT DOC 2.0",
        enforced_seconds=_delay("api.gdeltproject.org"),
        stated_seconds=5.0,
        stated="The project asks for at most one request every five seconds.",
        extra=(
            "The README also describes a one-request-every-eight-seconds limit. "
            "A limit rejection waits 30 seconds. Requests are spaced, not sent together."
        ),
    ),
    "nominatim.openstreetmap.org": HostWindow(
        host="nominatim.openstreetmap.org",
        source="Nominatim",
        enforced_seconds=_delay("nominatim.openstreetmap.org"),
        stated_seconds=1.0,
        stated="Nominatim's public instance is limited to one request per second.",
    ),
    "query.wikidata.org": HostWindow(
        host="query.wikidata.org",
        source="Wikidata",
        enforced_seconds=_delay("query.wikidata.org"),
        stated_seconds=None,
        stated="This collector spaces Wikidata requests.",
    ),
    "www.sec.gov": HostWindow(
        host="www.sec.gov",
        source="SEC",
        enforced_seconds=_delay("www.sec.gov"),
        stated_seconds=None,
        stated="This collector spaces SEC requests and sends an identifying User-Agent.",
    ),
    "data.sec.gov": HostWindow(
        host="data.sec.gov",
        source="SEC",
        enforced_seconds=_delay("data.sec.gov"),
        stated_seconds=None,
        stated="This collector spaces SEC requests and sends an identifying User-Agent.",
    ),
    "efts.sec.gov": HostWindow(
        host="efts.sec.gov",
        source="SEC",
        enforced_seconds=_delay("efts.sec.gov"),
        stated_seconds=None,
        stated="This collector spaces SEC requests and sends an identifying User-Agent.",
    ),
    "overpass-api.de": HostWindow(
        host="overpass-api.de",
        source="Overpass API",
        enforced_seconds=_delay("overpass-api.de"),
        stated_seconds=None,
        stated="This collector spaces Overpass requests.",
    ),
    "api.adsb.lol": HostWindow(
        host="api.adsb.lol",
        source="adsb.lol",
        enforced_seconds=_delay("api.adsb.lol"),
        stated_seconds=None,
        stated="This collector spaces adsb.lol requests.",
        extra=(
            "Anonymous use is capped per IP. The cap's time window is not stated in the collector. "
            "The cap is not bypassed."
        ),
    ),
    "stats.bis.org": HostWindow(
        host="stats.bis.org",
        source="BIS",
        enforced_seconds=_delay("stats.bis.org"),
        stated_seconds=None,
        stated="This collector spaces BIS requests.",
    ),
    "opensky-network.org": HostWindow(
        host="opensky-network.org",
        source="OpenSky",
        enforced_seconds=_delay("opensky-network.org"),
        stated_seconds=None,
        stated="This collector spaces OpenSky requests.",
    ),
    "data-api.ecb.europa.eu": HostWindow(
        host="data-api.ecb.europa.eu",
        source="ECB Data Portal",
        enforced_seconds=_delay("data-api.ecb.europa.eu"),
        stated_seconds=None,
        stated="This collector spaces ECB Data Portal requests by half a second.",
        extra=(
            "On 11 December 2026 this collector's user agent received HTTP 503 Security Check "
            "after earlier calls. The length of that block is not published. The user agent will "
            "not be changed, and the request will not be rewritten to get past a security check, "
            "captcha, WAF, Cloudflare, or Turnstile page."
        ),
        warn_even_for_one=True,
    ),
}


# Not a timed quota. Named because the fetcher already recorded a WAF challenge.
SPECIAL_WINDOWS: dict[str, dict[str, str]] = {
    "www.usgs.gov": {
        "source": "USGS",
        "window": "No timed quota is recorded. A WAF challenge has been observed on www.usgs.gov.",
        "message": (
            "www.usgs.gov has served a WAF challenge to this collector. "
            "The fetch will not try to pass a WAF, captcha, Cloudflare, or Turnstile page. "
            "The collector already requests the official pubs.usgs.gov page as the documented alternate."
        ),
    },
}


def guard_seconds(window: HostWindow) -> float:
    stated = window.stated_seconds or 0.0
    return max(window.enforced_seconds, stated)


def remaining_seconds(last_iso: str | None, now: datetime, spacing: float) -> float:
    if not last_iso or spacing <= 0:
        return 0.0
    last = datetime.fromisoformat(last_iso.replace("Z", "+00:00"))
    if last.tzinfo is None:
        last = last.replace(tzinfo=timezone.utc)
    delta = spacing - (now - last).total_seconds()
    return max(0.0, delta)


def assess_selection(plans_by_id: dict, operation_ids: list[str], *, now: datetime, last_seen: dict[str, str]) -> list[dict]:
    """Return warnings for a selection. An empty list means no known window is in play."""
    calls: dict[str, list[str]] = {}
    for operation_id in operation_ids:
        plan = plans_by_id.get(operation_id)
        if plan is None:
            continue
        for call in plan.calls:
            host = urlparse(call.url).netloc
            if not host:
                continue
            calls.setdefault(host, []).append(operation_id)

    warnings: list[dict] = []
    for host, op_ids in calls.items():
        ordered = list(dict.fromkeys(op_ids))
        window = HOST_WINDOWS.get(host)
        if window is not None:
            spacing = guard_seconds(window)
            remaining = remaining_seconds(last_seen.get(host), now, spacing)
            burst = len(op_ids) >= 2
            if not burst and remaining <= 0 and not window.warn_even_for_one:
                continue
            warnings.append(_host_warning(window, ordered, remaining=remaining, burst=burst, last_iso=last_seen.get(host)))
        special = SPECIAL_WINDOWS.get(host)
        if special is not None:
            warnings.append(
                {
                    "severity": "window",
                    "source": special["source"],
                    "host": host,
                    "window": special["window"],
                    "window_seconds": None,
                    "enforced_seconds": None,
                    "operations": ordered,
                    "reason": "known_control",
                    "remaining_seconds": None,
                    "message": f"{special['source']} ({host}): {', '.join(ordered)}. {special['message']}",
                }
            )
    return warnings


def _host_warning(window: HostWindow, operations: list[str], *, remaining: float, burst: bool, last_iso: str | None) -> dict:
    spacing = guard_seconds(window)
    if window.stated_seconds is not None:
        window_text = (
            f"{_seconds(window.stated_seconds)} stated by the source; "
            f"this collector waits {_seconds(window.enforced_seconds)}"
        )
    else:
        window_text = f"collector spacing {_seconds(window.enforced_seconds)}"
    reasons = []
    if burst:
        reasons.append("burst")
    if remaining > 0:
        reasons.append("cooldown")
    if window.warn_even_for_one:
        reasons.append("known_control")
    sentences = [f"{window.source} ({window.host}): {', '.join(operations)}.", window.stated]
    if burst:
        sentences.append(
            "Starting these requests together would violate that window. "
            "They will be spaced, not sent as a burst."
        )
    if remaining > 0:
        sentences.append(
            f"The last request to this host was at {last_iso}, inside the {_seconds(spacing)} guard. "
            f"About {remaining:.0f} seconds remain. The fetch will wait that out."
        )
    if window.extra:
        sentences.append(window.extra)
    return {
        "severity": "window",
        "source": window.source,
        "host": window.host,
        "window": window_text,
        "window_seconds": window.stated_seconds if window.stated_seconds is not None else window.enforced_seconds,
        "enforced_seconds": window.enforced_seconds,
        "operations": operations,
        "reason": "+".join(reasons) if reasons else "window",
        "remaining_seconds": round(remaining, 3) if remaining > 0 else None,
        "message": " ".join(sentences),
    }


def _seconds(value: float) -> str:
    if value < 1:
        return f"{value:g} seconds"
    if value == int(value):
        unit = "second" if value == 1 else "seconds"
        return f"{int(value)} {unit}"
    return f"{value:g} seconds"
