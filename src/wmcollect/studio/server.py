"""HTTP server for the snapshot studio. Bind it on the loopback interface."""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

from wmcollect.studio.archive import Studio
from wmcollect.studio.documents import document_index, read_document

STATIC = Path(__file__).resolve().parent / "static"
_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".svg": "image/svg+xml",
}


def bind_server(studio: Studio, host: str = "127.0.0.1", port: int = 0) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((host, port), _handler(studio))


def serve(host: str = "127.0.0.1", port: int = 43123, root: Path | None = None, studio: Studio | None = None) -> None:
    app = studio or Studio(Path(root) if root is not None else Path.cwd())
    httpd = bind_server(app, host, port)
    print(f"Snapshot studio at http://{httpd.server_address[0]}:{httpd.server_address[1]}/", flush=True)
    httpd.serve_forever()


def _handler(studio: Studio):
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def do_GET(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            path = unquote(parsed.path)
            try:
                if path in {"/", "/index.html"}:
                    self._file(STATIC / "index.html")
                    return
                if path.startswith("/static/"):
                    self._static(path[len("/static/") :])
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
                self._json(403, {"error": "Cross-site writes are refused."})
                return
            parsed = urlparse(self.path)
            try:
                body = _read_body(self)
                ids = body.get("operation_ids")
                if parsed.path == "/api/warnings":
                    self._json(200, {"warnings": studio.warnings_for(ids or [])})
                    return
                if parsed.path == "/api/runs":
                    manifest = studio.start(ids or [])
                    self._json(202, manifest)
                    return
                self._json(404, {"error": "Not found."})
            except ValueError as exc:
                self._json(400, {"error": str(exc)})
            except Exception as exc:  # noqa: BLE001
                self._json(500, {"error": f"{type(exc).__name__}: {exc}"})

        def log_message(self, fmt: str, *args) -> None:
            print(f"{self.address_string()} {fmt % args}", flush=True)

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
            self.end_headers()
            self.wfile.write(payload)

        def _json(self, status: int, payload: dict) -> None:
            body = json.dumps(payload).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

    return Handler


def _cross_site(headers) -> bool:
    site = headers.get("Sec-Fetch-Site")
    if not site:
        return False
    return site.lower() not in {"same-origin", "none"}


def _read_body(handler: BaseHTTPRequestHandler) -> dict:
    length = int(handler.headers.get("Content-Length") or "0")
    if length < 0 or length > 1_000_000:
        raise ValueError("Request body is too large.")
    raw = handler.rfile.read(length) if length else b"{}"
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
    serve(args.host, args.port)
    return 0
