"""Runtime password gate for the snapshot studio.

The password comes from the environment. It is never written to disk by this module.
Loopback can stay open when no password is set. Any other bind address must have one.
"""

from __future__ import annotations

import hashlib
import hmac
import ipaddress
import os
import secrets
import threading
from collections.abc import Mapping
from urllib.parse import parse_qs

PASSWORD_ENV = "WM_STUDIO_PASSWORD"
COOKIE_NAME = "wmstudio_session"
_MAX_SESSIONS = 64


class PublicBindError(RuntimeError):
    """Raised when a non-loopback bind is attempted without a password."""


def password_from_env(environ: Mapping[str, str] | None = None) -> str | None:
    """Return the configured password, or None when it is unset or blank."""
    env = os.environ if environ is None else environ
    raw = env.get(PASSWORD_ENV)
    if raw is None:
        return None
    value = raw.strip()
    return value or None


def is_loopback_host(host: str) -> bool:
    """True for localhost and literal loopback addresses, including IPv4-mapped ones."""
    value = (host or "").strip().lower()
    if value == "localhost":
        return True
    try:
        parsed = ipaddress.ip_address(value)
    except ValueError:
        return False
    if parsed.is_loopback:
        return True
    mapped = getattr(parsed, "ipv4_mapped", None)
    return bool(mapped is not None and mapped.is_loopback)


def guard_bind(host: str, password: str | None) -> None:
    """Refuse a public bind when no password is configured.

    Call this before opening a socket. The message does not include the password.
    """
    if password:
        return
    if is_loopback_host(host):
        return
    raise PublicBindError(
        "Refusing to listen on a non-loopback address without WM_STUDIO_PASSWORD. "
        "Set that variable in the environment, or bind to 127.0.0.1."
    )


def passwords_match(supplied: str, expected: str) -> bool:
    """Compare passwords without short-circuiting on the first differing character."""
    if not isinstance(supplied, str) or not isinstance(expected, str):
        return False
    left = hashlib.sha256(supplied.encode("utf-8")).digest()
    right = hashlib.sha256(expected.encode("utf-8")).digest()
    return hmac.compare_digest(left, right)


class Gate:
    """Session gate. A missing password means local loopback use stays open."""

    def __init__(self, password: str | None) -> None:
        self.required = bool(password)
        self._password = password or ""
        self._sessions: dict[str, None] = {}
        self._lock = threading.Lock()

    def login(self, supplied: str) -> str | None:
        """Return a new session token, or None when the password does not match."""
        if not self.required or not passwords_match(supplied, self._password):
            return None
        token = secrets.token_urlsafe(32)
        with self._lock:
            if len(self._sessions) >= _MAX_SESSIONS:
                self._sessions.clear()
            self._sessions[token] = None
        return token

    def accepts(self, cookie_header: str | None) -> bool:
        if not self.required:
            return True
        token = session_token(cookie_header)
        if not token:
            return False
        with self._lock:
            return token in self._sessions


def session_token(cookie_header: str | None) -> str:
    if not cookie_header:
        return ""
    for part in cookie_header.split(";"):
        name, separator, value = part.strip().partition("=")
        if separator and name == COOKIE_NAME:
            return value.strip()
    return ""


def session_cookie(token: str, secure: bool) -> str:
    pieces = [
        f"{COOKIE_NAME}={token}",
        "HttpOnly",
        "SameSite=Strict",
        "Path=/",
        "Max-Age=43200",
    ]
    if secure:
        pieces.append("Secure")
    return "; ".join(pieces)


def request_is_https(headers) -> bool:
    proto = (headers.get("X-Forwarded-Proto") or "").split(",")[0].strip().lower()
    if proto == "https":
        return True
    forwarded = (headers.get("Forwarded") or "").lower()
    return "proto=https" in forwarded


def posted_password(content_type: str, raw: bytes) -> str:
    """Read a password from a JSON or form body. The value is not logged here."""
    kind = (content_type or "").split(";")[0].strip().lower()
    if kind == "application/json":
        import json

        try:
            payload = json.loads(raw.decode("utf-8") if raw else "{}")
        except json.JSONDecodeError as exc:
            raise ValueError("Expected a JSON object.") from exc
        if not isinstance(payload, dict):
            raise ValueError("Expected a JSON object.")
        value = payload.get("password")
        if not isinstance(value, str):
            raise ValueError("Expected a password.")
        return value
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("Expected a password.") from exc
    found = parse_qs(text, keep_blank_values=True).get("password") or []
    if not found or not isinstance(found[0], str):
        raise ValueError("Expected a password.")
    return found[0]


def login_page(rejected: bool) -> bytes:
    """Self-contained password prompt. It contains no stored runs or documents."""
    message = "That password was not accepted." if rejected else ""
    message_html = f'<p class="error" role="alert">{_escape(message)}</p>' if message else ""
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Snapshot studio</title>
  <style>
    * {{ box-sizing: border-box; }}
    html {{ overflow-x: hidden; }}
    body {{
      margin: 0;
      min-height: 100dvh;
      display: flex;
      background: #f3efe6;
      color: #1c1915;
      font-family: "Segoe UI", system-ui, sans-serif;
      line-height: 1.45;
      overflow-x: hidden;
    }}
    main {{
      width: min(28rem, calc(100% - 1.5rem));
      margin: auto;
      padding: 1.25rem 0 calc(1.25rem + env(safe-area-inset-bottom));
    }}
    .eyebrow {{
      margin: 0;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      font-size: 0.72rem;
      color: #5c564c;
    }}
    h1 {{
      margin: 0.2rem 0 0.4rem;
      font-family: Palatino, "Palatino Linotype", Georgia, serif;
      font-size: 1.7rem;
      font-weight: 600;
      overflow-wrap: anywhere;
    }}
    p {{ margin: 0 0 1rem; overflow-wrap: anywhere; }}
    form {{ display: grid; gap: 0.7rem; }}
    label {{ display: grid; gap: 0.35rem; font-size: 0.95rem; }}
    input, button {{
      width: 100%;
      min-height: 48px;
      font: inherit;
      font-size: 16px;
      border-radius: 12px;
    }}
    input {{
      padding: 0.55rem 0.7rem;
      border: 1px solid #d9d0c2;
      background: #fffdf8;
      color: #1c1915;
    }}
    button {{
      border: 0;
      background: #0c5c5c;
      color: #f4fffc;
      font-weight: 600;
    }}
    .error {{ color: #8d1d1d; margin: 0; }}
  </style>
</head>
<body>
  <main>
    <p class="eyebrow">WorldMonitor open collector</p>
    <h1>Snapshot studio</h1>
    <p>Enter the password to open stored runs, background documents, and fetches.</p>
    <form method="post" action="/api/login">
      <label for="password">Password
        <input id="password" name="password" type="password" autocomplete="current-password" required autofocus>
      </label>
      {message_html}
      <button type="submit">Continue</button>
    </form>
  </main>
</body>
</html>
"""
    return html.encode("utf-8")


def _escape(value: str) -> str:
    return (
        value.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )
