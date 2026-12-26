"""HTTP server for the snapshot studio.

Loopback stays open when no password is set. Any other address requires
WM_STUDIO_PASSWORD. A request without a session does not read data or start a fetch.
"""

from __future__ import annotations

import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

from wmcollect.studio.archive import Studio
from wmcollect.studio.auth import (
    Gate,
    PublicBindError,
    guard_bind,
    login_page,
    password_from_env,
    posted_password,
    request_is_https,
    session_cookie,
)
from wmcollect.studio.dashboard import build_dashboard
from wmcollect.studio.documents import document_index, read_document

STATIC = Path(__file__).resolve().parent / "static"
_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".svg": "image/svg+xml",
    ".json": "application/json; charset=utf-8",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
}


def bind_server(
    studio: Studio,
    host: str = "127.0.0.1",
    port: int = 0,
    password: str | None = None,
) -> ThreadingHTTPServer:
    """Bind the studio. Raises PublicBindError before opening a public socket with no password."""
    guard_bind(host, password)
    return ThreadingHTTPServer((host, port), _handler(studio, Gate(password)))


def serve(
    host: str = "127.0.0.1",
    port: int = 43123,
    root: Path | None = None,
    studio: Studio | None = None,
    password: str | None = None,
    environ=None,
) -> None:
    if password is None:
        password = password_from_env(environ)
    guard_bind(host, password)
    app = studio or Studio(Path(root) if root is not None else Path.cwd())
    httpd = bind_server(app, host, port, password=password)
    bound_host, bound_port = httpd.server_address[:2]
    print(f"Snapshot studio at http://{bound_host}:{bound_port}/", flush=True)
    if password:
        print("Password protection is on. Requests without a session are refused.", flush=True)
    httpd.serve_forever()


def _handler(studio: Studio, gate: Gate):
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def do_GET(self) -> None:  # noqa: N802
            if not self._allowed():
                return
            parsed = urlparse(self.path)
            path = unquote(parsed.path)
            try:
                if path in {"/", "/index.html"}:
                    self._file(STATIC / "index.html")
                    return
                if path.startswith("/static/"):
                    self._static(path[len("/static/") :])
                    return
                if path == "/api/dashboard":
                    params = parse_qs(parsed.query)
                    run_id = params.get("run", [None])[0]
                    self._json(200, build_dashboard(studio, run_id=run_id))
                    return
                if path == "/api/operations":
                    self._json(200, studio.inventory())
                    return
                if path == "/api/runs":
                    self._json(200, {"runs": studio.list_runs(), "archive": studio.archive_status})
                    return
                if path == "/api/docs":
                    self._json(200, document_index(studio.root))
                    return
                if path.startswith("/api/docs/"):
                    document = read_document(studio.root, path[len("/api/docs/") :])
                    if document is None:
                        self._json(404, {"error": "No such document."})
                        return
                    self._json(200, document)
                    return
                if path.startswith("/api/runs/"):
                    self._run(path[len("/api/runs/") :])
                    return
                self._json(404, {"error": "Not found."})
            except KeyError:
                self._json(404, {"error": "Not found."})
            except Exception as exc:  # noqa: BLE001 - one response, the server keeps running
                self._json(500, {"error": f"{type(exc).__name__}: {exc}"})

        def do_POST(self) -> None:  # noqa: N802
            if _cross_site(self.headers):
                self._discard_body()
                self._json(403, {"error": "Cross-site writes are refused."})
                return
            path = urlparse(self.path).path
            if path == "/api/login":
                self._login()
                return
            if not self._allowed():
                return
            try:
                body = _read_body(self)
                ids = body.get("operation_ids")
                if path == "/api/warnings":
                    self._json(200, {"warnings": studio.warnings_for(ids or [])})
                    return
                if path == "/api/runs":
                    manifest = studio.start(ids or [])
                    self._json(202, manifest)
                    return
                self._json(404, {"error": "Not found."})
            except ValueError as exc:
                self._json(400, {"error": str(exc)})
            except Exception as exc:  # noqa: BLE001
                self._json(500, {"error": f"{type(exc).__name__}: {exc}"})

        def log_message(self, fmt: str, *args) -> None:
            status = args[1] if len(args) > 1 else ""
            path = urlparse(self.path).path
            print(f"{self.address_string()} {self.command} {path} {status}", flush=True)

        def _allowed(self) -> bool:
            if gate.accepts(self.headers.get("Cookie")):
                return True
            self._discard_body()
            self._unauthorized(rejected=False)
            return False

        def _unauthorized(self, rejected: bool, prefer_html: bool = False) -> None:
            path = urlparse(self.path).path
            if path.startswith("/api/") and not prefer_html:
                message = "That password was not accepted." if rejected else "Password required."
                self._json(401, {"error": message})
                return
            self._html(401, login_page(rejected))

        def _login(self) -> None:
            if not gate.required:
                self._discard_body()
                self._json(404, {"error": "Not found."})
                return
            try:
                supplied = posted_password(self.headers.get("Content-Type") or "", _read_limited(self))
            except ValueError as exc:
                self._json(400, {"error": str(exc)})
                return
            token = gate.login(supplied)
            kind = (self.headers.get("Content-Type") or "").split(";")[0].strip().lower()
            if token is None:
                self._unauthorized(rejected=True, prefer_html=kind != "application/json")
                return
            cookie = session_cookie(token, request_is_https(self.headers))
            if kind == "application/json":
                self._json(200, {"ok": True}, {"Set-Cookie": cookie})
                return
            self.send_response(303)
            self.send_header("Location", "/")
            self.send_header("Set-Cookie", cookie)
            self.send_header("Content-Length", "0")
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.end_headers()

        def _run(self, rest: str) -> None:
            parts = [part for part in rest.split("/") if part]
            if len(parts) == 1:
                self._json(200, studio.run_detail(parts[0]))
                return
            if len(parts) == 3 and parts[1] == "operations":
                self._json(200, studio.operation(parts[0], parts[2]))
                return
            self._json(404, {"error": "Not found."})

        def _static(self, name: str) -> None:
            root = STATIC.resolve()
            path = (root / name).resolve()
            if not path.is_relative_to(root):
                self._json(404, {"error": "Not found."})
                return
            self._file(path)

        def _file(self, path: Path) -> None:
            if not path.is_file():
                self._json(404, {"error": "Not found."})
                return
            payload = path.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", _TYPES.get(path.suffix, "application/octet-stream"))
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(payload)

        def _html(self, status: int, payload: bytes) -> None:
            self.send_response(status)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.end_headers()
            self.wfile.write(payload)

        def _json(self, status: int, payload: dict, extra: dict | None = None) -> None:
            body = json.dumps(payload).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            for name, value in (extra or {}).items():
                self.send_header(name, value)
            self.end_headers()
            self.wfile.write(body)

        def _discard_body(self) -> None:
            length = _content_length(self)
            if length is None or length <= 0:
                return
            remaining = length
            while remaining:
                chunk = self.rfile.read(min(remaining, 65536))
                if not chunk:
                    break
                remaining -= len(chunk)

    return Handler


def _cross_site(headers) -> bool:
    site = headers.get("Sec-Fetch-Site")
    if not site:
        return False
    return site.lower() not in {"same-origin", "none"}


def _content_length(handler: BaseHTTPRequestHandler) -> int | None:
    raw = handler.headers.get("Content-Length")
    if raw is None:
        return 0
    try:
        length = int(raw)
    except ValueError:
        return None
    if length < 0 or length > 1_000_000:
        return None
    return length


def _read_limited(handler: BaseHTTPRequestHandler) -> bytes:
    length = _content_length(handler)
    if length is None:
        raise ValueError("Request body is too large.")
    return handler.rfile.read(length) if length else b""


def _read_body(handler: BaseHTTPRequestHandler) -> dict:
    raw = _read_limited(handler)
    if not raw:
        raw = b"{}"
    try:
        payload = json.loads(raw.decode("utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError("Expected a JSON object.") from exc
    if not isinstance(payload, dict):
        raise ValueError("Expected a JSON object.")
    return payload


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Serve the snapshot studio.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=43123)
    args = parser.parse_args()
    try:
        serve(args.host, args.port)
    except PublicBindError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    return 0
