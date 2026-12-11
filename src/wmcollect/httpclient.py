"""Polite HTTP client: host spacing, optional robots checks, truncation, samples."""

from __future__ import annotations

import hashlib
import json
import re
import ssl
import threading
import time
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen

from wmcollect.models import Call, CallResult
from wmcollect.redact import redact_headers, redact_url

USER_AGENT = (
    "worldmonitor-open-collector/0.1 "
    "(local research archive; +https://origin.cursor.com/git/hokching/tmp-3addbea462e62d26)"
)

HOST_DELAY = {
    "api.gdeltproject.org": 8.0,
    "nominatim.openstreetmap.org": 1.1,
    "query.wikidata.org": 1.0,
    "www.sec.gov": 0.4,
    "data.sec.gov": 0.4,
    "efts.sec.gov": 0.4,
    "overpass-api.de": 1.0,
    "api.adsb.lol": 0.6,
    "stats.bis.org": 0.5,
    "data-api.ecb.europa.eu": 0.5,
    "opensky-network.org": 1.0,
}
DEFAULT_DELAY = 0.25

_BLOCK_MARKERS = (
    "access denied",
    "just a moment",
    "security check",
    "enable javascript and cookies",
    "attention required",
)


class HttpClient:
    def __init__(self, user_agent: str = USER_AGENT) -> None:
        self.user_agent = user_agent
        self._locks: dict[str, threading.Lock] = {}
        self._guard = threading.Lock()
        self._last: dict[str, float] = {}
        self._robots: dict[str, list[str] | None] = {}
        self._cache: dict[str, CallResult] = {}
        self._inflight: dict[str, threading.Lock] = {}
        self._ssl = ssl.create_default_context()

    def fetch(self, call: Call, secrets: list[str] | None = None) -> list[CallResult]:
        if call.method == "WEBSOCKET":
            return [self._websocket(call, secrets)]
        primary = self._cached(call, secrets)
        results = [primary]
        if not primary.ok and call.fallbacks:
            for fallback in call.fallbacks:
                results.extend(self.fetch(fallback, secrets))
        if call.expand == "windy_first_image" and primary.ok:
            webcam_id = _nested_id(primary.sample)
            if webcam_id:
                image = Call(
                    "GET",
                    f"https://api.windy.com/webcams/api/v3/webcams/{webcam_id}/image",
                    "windy_image",
                    headers=dict(call.headers or {}),
                    note="Image for the first webcam id returned by the list call.",
                )
                results.append(self._cached(image, secrets))
        if call.follow_data_link and primary.ok and primary.content_kind == "official_page":
            link = _data_link(primary.sample, primary.final_url)
            if link:
                follow = Call(
                    "GET",
                    link,
                    f"{call.label}_file",
                    check_robots=True,
                    max_bytes=min(call.max_bytes, 500_000),
                    timeout=call.timeout,
                    note="Data link discovered on the official page.",
                )
                results.append(self._cached(follow, secrets))
        if call.expand == "hn_first_item" and primary.ok and isinstance(primary.sample, dict):
            ids = primary.sample.get("preview")
            if isinstance(ids, list) and ids and isinstance(ids[0], int):
                item = Call(
                    "GET",
                    f"https://hacker-news.firebaseio.com/v0/item/{ids[0]}.json",
                    "hackernews_item",
                    timeout=call.timeout,
                    note="First id returned by the official top-stories list.",
                )
                results.append(self._cached(item, secrets))
        return results

    def _cached(self, call: Call, secrets: list[str] | None) -> CallResult:
        key = _cache_key(call)
        with self._guard:
            inflight = self._inflight.get(key)
            if inflight is None:
                inflight = threading.Lock()
                self._inflight[key] = inflight
        with inflight:
            with self._guard:
                cached = self._cache.get(key)
            if cached is not None:
                return CallResult(
                    label=call.label,
                    requested_url=cached.requested_url,
                    final_url=cached.final_url,
                    status=cached.status,
                    content_type=cached.content_type,
                    nbytes=cached.nbytes,
                    truncated=cached.truncated,
                    content_kind=cached.content_kind,
                    sample=cached.sample,
                    ok=cached.ok,
                    error=cached.error,
                    retrieved_at=cached.retrieved_at,
                    robots=cached.robots,
                    shared=True,
                    note=call.note or cached.note,
                )
            result = self._execute(call, secrets)
            with self._guard:
                self._cache[key] = result
            return result

    def _execute(self, call: Call, secrets: list[str] | None) -> CallResult:
        host = urlparse(call.url).netloc
        if call.check_robots and not self._robots_allow(call):
            return _failure(call, secrets, error="robots_disallowed", robots="disallowed")
        delay = HOST_DELAY.get(host, DEFAULT_DELAY)
        lock = self._host_lock(host)
        with lock:
            elapsed = time.monotonic() - self._last.get(host, 0.0)
            if elapsed < delay:
                time.sleep(delay - elapsed)
            self._last[host] = time.monotonic()
            result = self._attempt(call, secrets)
            attempts = 0
            while attempts < 3 and _should_retry(host, result):
                attempts += 1
                pause = 8.0 if host == "api.gdeltproject.org" or result.status == 429 else 2.0
                time.sleep(pause)
                self._last[host] = time.monotonic()
                retried = self._attempt(call, secrets)
                result = retried
                if result.ok:
                    break
            return result

    def _attempt(self, call: Call, secrets: list[str] | None) -> CallResult:
        requested = _full_url(call)
        headers = {"User-Agent": self.user_agent, "Accept": "*/*"}
        if call.headers:
            headers.update(call.headers)
        if call.content_type:
            headers["Content-Type"] = call.content_type
        request = Request(requested, data=call.body, headers=headers, method=call.method)
        try:
            with urlopen(request, timeout=call.timeout, context=self._ssl) as response:
                payload = response.read(call.max_bytes + 1)
                truncated = len(payload) > call.max_bytes
                if truncated:
                    payload = payload[: call.max_bytes]
                status = getattr(response, "status", 200)
                content_type = response.headers.get("Content-Type", "")
                final_url = response.geturl()
        except HTTPError as exc:
            payload = exc.read(8_000)
            return _result_from_bytes(
                call,
                secrets,
                status=exc.code,
                payload=payload,
                content_type=exc.headers.get("Content-Type", "") if exc.headers else "",
                final_url=requested,
                truncated=False,
                error=f"http_{exc.code}",
            )
        except URLError as exc:
            reason = str(exc.reason)
            kind = "timeout" if "timed out" in reason.lower() else "network_error"
            return _failure(call, secrets, error=f"{kind}: {reason[:240]}")
        except TimeoutError as exc:
            return _failure(call, secrets, error=f"timeout: {exc}")
        return _result_from_bytes(
            call,
            secrets,
            status=status,
            payload=payload,
            content_type=content_type,
            final_url=final_url,
            truncated=truncated,
            error=None,
        )

    def _robots_allow(self, call: Call) -> bool:
        host = urlparse(call.url).netloc
        rules = self._robots_rules(host, call.url)
        if not rules:
            return True
        path = urlparse(call.url).path or "/"
        for rule in rules:
            if rule and path.startswith(rule):
                return False
        return True

    def _robots_rules(self, host: str, sample_url: str) -> list[str] | None:
        with self._guard:
            if host in self._robots:
                return self._robots[host]
        scheme = urlparse(sample_url).scheme or "https"
        robots_url = f"{scheme}://{host}/robots.txt"
        try:
            request = Request(robots_url, headers={"User-Agent": self.user_agent})
            with urlopen(request, timeout=12, context=self._ssl) as response:
                text = response.read(100_000).decode("utf-8", "replace")
            rules = _parse_robots(text, self.user_agent)
        except (HTTPError, URLError, TimeoutError, OSError):
            rules = None
        with self._guard:
            self._robots[host] = rules
        return rules

    def _websocket(self, call: Call, secrets: list[str] | None) -> CallResult:
        try:
            payload = _websocket_one(call.url, call.body or b"{}", timeout=call.timeout)
        except Exception as exc:  # noqa: BLE001 - one upstream message, any failure is recorded
            return _failure(call, secrets, error=f"websocket: {type(exc).__name__}: {exc}"[:300])
        return _result_from_bytes(
            call,
            secrets,
            status=200,
            payload=payload,
            content_type="application/json",
            final_url=call.url,
            truncated=len(payload) >= call.max_bytes,
            error=None,
        )

    def _host_lock(self, host: str) -> threading.Lock:
        with self._guard:
            lock = self._locks.get(host)
            if lock is None:
                lock = threading.Lock()
                self._locks[host] = lock
            return lock


def _should_retry(host: str, result: CallResult) -> bool:
    """Repeat the same request after a rate limit, a timeout, or an ECB HTTP 503.

    The ECB data API has returned a 503 security page for a URL that later
    returns CSV. The retry sends that same request again. It does not change
    the URL or headers, and it does not try to pass a captcha or a WAF.
    """
    if result.ok:
        return False
    if result.status == 429 or (result.error or "").startswith("timeout"):
        return True
    return host == "data-api.ecb.europa.eu" and result.status == 503


def _full_url(call: Call) -> str:
    if not call.params:
        return call.url
    from urllib.parse import urlencode

    joiner = "&" if "?" in call.url else "?"
    return call.url + joiner + urlencode(call.params)


def _cache_key(call: Call) -> str:
    body = call.body or b""
    digest = hashlib.sha256(body).hexdigest()[:12]
    return f"{call.method}|{_full_url(call)}|{digest}"


def _failure(call: Call, secrets: list[str] | None, error: str, robots: str = "allowed") -> CallResult:
    return CallResult(
        label=call.label,
        requested_url=redact_url(_full_url(call), secrets),
        final_url="",
        status=None,
        content_type="",
        nbytes=0,
        truncated=False,
        content_kind="",
        sample=None,
        ok=False,
        error=error,
        retrieved_at=_now(),
        robots=robots,
        note=call.note,
    )


def _result_from_bytes(
    call: Call,
    secrets: list[str] | None,
    *,
    status: int,
    payload: bytes,
    content_type: str,
    final_url: str,
    truncated: bool,
    error: str | None,
) -> CallResult:
    text = payload.decode("utf-8", "replace")
    blocked = _interstitial(status, text, content_type)
    kind, sample = _sample(text, content_type, payload)
    gdelt_error = _gdelt_rejected(final_url, text)
    ok = 200 <= status < 300 and not blocked and error is None and not gdelt_error
    if blocked:
        ok = False
        error = "blocked_or_interstitial"
    elif gdelt_error:
        ok = False
        error = "gdelt_query_rejected"
        kind = "official_page" if "html" in content_type.lower() or text.lstrip().startswith("<") else kind
    if ok and kind == "official_page" and not text.strip():
        ok = False
        error = "empty_body"
    return CallResult(
        label=call.label,
        requested_url=redact_url(_full_url(call), secrets),
        final_url=redact_url(final_url, secrets),
        status=status,
        content_type=content_type.split(";")[0].strip(),
        nbytes=len(payload),
        truncated=truncated,
        content_kind=kind if ok else "",
        sample=sample if ok else {"excerpt": text[:400]},
        ok=ok,
        error=error,
        retrieved_at=_now(),
        robots="allowed" if not call.check_robots else "checked",
        note=call.note,
    )


def _gdelt_rejected(url: str, text: str) -> bool:
    if "gdeltproject.org" not in url:
        return False
    lowered = text[:500].lower()
    return any(
        phrase in lowered
        for phrase in ("please limit requests", "invalid mode", "must be surrounded", "invalid query")
    )


def _interstitial(status: int, text: str, content_type: str) -> bool:
    if status >= 400:
        return False
    lowered = text[:2_000].lower()
    if "html" not in content_type.lower() and not lowered.startswith("<!doctype html") and not lowered.startswith("<html"):
        return False
    return any(marker in lowered for marker in _BLOCK_MARKERS)


def _sample(text: str, content_type: str, payload: bytes):
    ctype = content_type.lower()
    stripped = text.lstrip()
    if "json" in ctype or stripped.startswith("{") or stripped.startswith("["):
        try:
            parsed = json.loads(text)
        except json.JSONDecodeError:
            parsed = None
        if parsed is not None:
            kind = "metadata" if _looks_like_metadata(parsed) else "dataset"
            return kind, _shrink(parsed)
    if "csv" in ctype or _looks_like_csv(text):
        lines = text.splitlines()
        head = lines[:12]
        tail = lines[-6:] if len(lines) > 18 else []
        return "dataset", {"lines": head, "tail": tail, "line_count_in_sample": len(lines)}
    if any(token in ctype for token in ("xml", "rss", "atom")) or stripped.startswith("<?xml") or stripped.startswith("<rss"):
        kind = "feed" if any(token in (ctype + stripped[:200].lower()) for token in ("rss", "atom", "<feed")) else "dataset"
        return kind, text[:4_000]
    if "html" in ctype or stripped.lower().startswith("<!doctype html") or stripped.lower().startswith("<html"):
        return "official_page", _html_sample(text)
    if text and _mostly_text(payload):
        return "dataset", text[:4_000]
    return "binary", {"bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest()}


def _looks_like_metadata(parsed: object) -> bool:
    if not isinstance(parsed, dict):
        return False
    data = parsed.get("data")
    if isinstance(data, dict) and "dataflows" in data and "dataSets" not in parsed:
        return True
    return False


def _looks_like_csv(text: str) -> bool:
    lines = [line for line in text.splitlines() if line.strip()][:3]
    return len(lines) >= 2 and all("," in line for line in lines)


def _mostly_text(payload: bytes) -> bool:
    if not payload:
        return False
    sample = payload[:2_000]
    weird = sum(byte < 9 or (13 < byte < 32) for byte in sample)
    return weird / len(sample) < 0.05


def _shrink(value, depth: int = 0):
    if depth > 4:
        return "…"
    if isinstance(value, list):
        preview = [_shrink(item, depth + 1) for item in value[:2]]
        if len(value) > 2:
            return {"preview": preview, "omitted": len(value) - 2, "length": len(value)}
        if value and isinstance(value[0], int):
            return {"preview": value[:3], "length": len(value)}
        return preview
    if isinstance(value, dict):
        items = list(value.items())
        kept = {key: _shrink(item, depth + 1) for key, item in items[:12]}
        if len(items) > 12:
            kept["_omitted_keys"] = [key for key, _ in items[12:20]]
        return kept
    if isinstance(value, str) and len(value) > 500:
        return value[:500] + "…"
    return value


def _html_sample(text: str) -> dict[str, object]:
    title_match = re.search(r"<title[^>]*>(.*?)</title>", text, flags=re.I | re.S)
    title = re.sub(r"\s+", " ", title_match.group(1)).strip() if title_match else ""
    cleaned = re.sub(r"(?is)<script[^>]*>.*?</script>", " ", text)
    cleaned = re.sub(r"(?is)<style[^>]*>.*?</style>", " ", cleaned)
    cleaned = re.sub(r"(?is)<[^>]+>", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    hrefs = re.findall(r'href=["\']([^"\']+)["\']', text, flags=re.I)
    data_links: list[str] = []
    other: list[str] = []
    for href in hrefs:
        low = href.lower().split("?", 1)[0]
        if low.endswith((".csv", ".json", ".xml", ".rss", ".atom", ".geojson", ".tsv", ".txt")) or low.rstrip("/").endswith("/feed"):
            data_links.append(href)
        else:
            other.append(href)
    return {
        "title": title[:300],
        "text": cleaned[:1_200],
        "hrefs": (data_links + other)[:12],
    }


def _data_link(sample, base_url: str) -> str | None:
    if not isinstance(sample, dict):
        return None
    hrefs = sample.get("hrefs") or []
    # The stored sample only keeps 8 hrefs. Re-scan is not possible without the body.
    # Follow uses those hrefs plus any absolute data URLs in the text excerpt.
    text = sample.get("text") or ""
    candidates = list(hrefs) + re.findall(r"https?://[^\s\"']+\.(?:csv|json|xml)", text, flags=re.I)
    host = urlparse(base_url).netloc
    absolute: list[str] = []
    for href in candidates:
        if href.startswith(("javascript:", "#", "mailto:")):
            continue
        joined = urljoin(base_url, href)
        path = urlparse(joined).path.lower()
        if path.endswith((".csv", ".json", ".xml", ".rss", ".atom", ".geojson", ".tsv", ".txt")) or path.rstrip("/").endswith("/feed"):
            absolute.append(joined)
    same = [item for item in absolute if urlparse(item).netloc == host]
    return (same or absolute or [None])[0]


def _parse_robots(text: str, user_agent: str) -> list[str] | None:
    if "user-agent" not in text.lower():
        return None
    groups: list[tuple[list[str], list[str]]] = []
    agents: list[str] = []
    disallows: list[str] = []
    seen_rule = False

    def flush() -> None:
        nonlocal agents, disallows, seen_rule
        if agents:
            groups.append((agents, disallows))
        agents, disallows, seen_rule = [], [], False

    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        key, value = line.split(":", 1)
        key = key.strip().lower()
        value = value.strip()
        if key == "user-agent":
            if seen_rule:
                flush()
            agents.append(value.lower())
        elif key == "disallow":
            seen_rule = True
            disallows.append(value)
    flush()
    token = user_agent.split("/", 1)[0].lower()
    specific: list[str] | None = None
    wildcard: list[str] | None = None
    for agents, rules in groups:
        if "*" in agents:
            wildcard = rules
        if any(token in agent or agent in token for agent in agents if agent != "*"):
            specific = rules
    chosen = specific if specific is not None else wildcard
    return chosen or []


def _nested_id(value) -> str | None:
    if isinstance(value, dict):
        for key in ("webcamId", "webcam_id", "id"):
            found = value.get(key)
            if isinstance(found, (str, int)) and str(found).isdigit():
                return str(found)
        for item in value.values():
            found = _nested_id(item)
            if found:
                return found
    if isinstance(value, list):
        for item in value:
            found = _nested_id(item)
            if found:
                return found
    return None


def _websocket_one(url: str, payload: bytes, timeout: float) -> bytes:
    """Open one TLS websocket, send one text frame, return the first data frame."""
    import base64
    import os
    import socket
    import struct

    parsed = urlparse(url)
    host = parsed.hostname or ""
    port = parsed.port or 443
    path = parsed.path or "/"
    if parsed.query:
        path = path + "?" + parsed.query
    key = base64.b64encode(os.urandom(16)).decode()
    sock = socket.create_connection((host, port), timeout=timeout)
    try:
        tls = ssl.create_default_context().wrap_socket(sock, server_hostname=host)
        request = (
            f"GET {path} HTTP/1.1\r\n"
            f"Host: {host}\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            "Sec-WebSocket-Version: 13\r\n"
            f"User-Agent: {USER_AGENT}\r\n\r\n"
        )
        tls.sendall(request.encode())
        header = b""
        while b"\r\n\r\n" not in header:
            chunk = tls.recv(4096)
            if not chunk:
                break
            header += chunk
            if len(header) > 20_000:
                break
        if b" 101 " not in header.split(b"\r\n", 1)[0]:
            raise ConnectionError("websocket upgrade was not accepted")
        mask = os.urandom(4)
        data = payload[:20_000]
        frame = bytes([0x81, 0x80 | len(data)]) + mask + bytes(byte ^ mask[i % 4] for i, byte in enumerate(data))
        tls.sendall(frame)
        raw = tls.recv(8)
        if len(raw) < 2:
            raise ConnectionError("empty websocket frame")
        length = raw[1] & 0x7F
        if length == 126:
            extra = tls.recv(2)
            length = struct.unpack("!H", extra)[0]
        elif length == 127:
            extra = tls.recv(8)
            length = struct.unpack("!Q", extra)[0]
        length = min(length, 100_000)
        body = b""
        while len(body) < length:
            chunk = tls.recv(length - len(body))
            if not chunk:
                break
            body += chunk
        close = bytes([0x88, 0x80]) + os.urandom(4)
        tls.sendall(close)
        return body
    finally:
        sock.close()


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
