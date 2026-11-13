"""Atlas local API. Loopback by default; remote bind requires a bearer token."""
from __future__ import annotations
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
import hashlib, json, os, secrets

from .contracts import new_envelope, validate_envelope
from .registry import snapshot
from .dependencies import dependency_snapshot, plan_operation
from .dispatch import dispatch_local
from .relay_airfoils import naca4, validate_relay_graph
from .io import decode_input, encode_output

ROOT = Path(__file__).resolve().parent
WEBTV = ROOT.parent / "webtv-os"
SINGULARITY = ROOT.parent / "singularity"
HOST = os.environ.get("GAIA_ATLAS_HOST", "127.0.0.1")
PORT = int(os.environ.get("GAIA_ATLAS_PORT", "8770"))
TOKEN = os.environ.get("GAIA_ATLAS_TOKEN", "")
MAX_BODY = 2 * 1024 * 1024


class Handler(BaseHTTPRequestHandler):
    server_version = "GAIA-Atlas/1.2"

    def _authorized(self):
        if self.client_address[0] in {"127.0.0.1", "::1"} and not TOKEN:
            return True
        supplied = self.headers.get("Authorization", "")
        return bool(TOKEN) and secrets.compare_digest(supplied, "Bearer " + TOKEN)

    def _json(self, status, value):
        raw = json.dumps(value, ensure_ascii=False, allow_nan=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(raw)

    def _static_from(self, root, filename, content_type):
        target = (root / filename).resolve()
        if root.resolve() not in target.parents or not target.is_file():
            return self._json(404, {"error": "not found"})
        raw = target.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; media-src 'self' blob:; object-src 'none'; base-uri 'none'; frame-ancestors 'none'")
        self.send_header("Referrer-Policy", "no-referrer")
        self.end_headers()
        self.wfile.write(raw)

    def _static(self, filename, content_type):
        return self._static_from(WEBTV, filename, content_type)

    def _singularity_static(self, filename, content_type):
        return self._static_from(SINGULARITY, filename, content_type)

    def _read(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError as exc:
            raise ValueError("invalid Content-Length") from exc
        if length < 1 or length > MAX_BODY:
            raise ValueError("request body missing or exceeds 2 MiB")
        raw = self.rfile.read(length)
        if len(raw) != length:
            raise ValueError("incomplete request body")
        value = json.loads(raw.decode("utf-8"))
        if not isinstance(value, dict):
            raise ValueError("request JSON must be an object")
        return value

    def do_GET(self):
        if not self._authorized():
            return self._json(401, {"error": "unauthorized"})
        path = urlparse(self.path).path
        if path in {"/webtv/", "/webtv/index.html"}:
            return self._static("index.html", "text/html; charset=utf-8")
        if path == "/webtv/sw.js":
            return self._static("sw.js", "text/javascript; charset=utf-8")
        if path == "/webtv/app.js":
            return self._static("app.js", "text/javascript; charset=utf-8")
        if path in {"/singularity/", "/singularity/index.html"}:
            return self._singularity_static("index.html", "text/html; charset=utf-8")
        if path == "/singularity/app.js":
            return self._singularity_static("app.js", "text/javascript; charset=utf-8")
        if path == "/singularity/manifest.json":
            return self._singularity_static("manifest.json", "application/manifest+json; charset=utf-8")
        if path == "/api/atlas/health":
            return self._json(200, {"ok": True, "service": "gaia-atlas", "version": "1.2.0"})
        if path == "/api/atlas/capabilities":
            return self._json(200, snapshot())
        if path == "/api/atlas/dependencies":
            return self._json(200, dependency_snapshot(snapshot()))
        if path == "/api/webtv/manifest":
            return self._json(200, {"name": "GAIA WebTV OS", "short_name": "GAIA TV",
                "start_url": "/webtv/", "display": "standalone",
                "background_color": "#080b12", "theme_color": "#111827", "icons": []})
        if path == "/api/webtv/playlist":
            return self._json(200, {"items": [], "note": "Add user-authorized media sources; no channels are preloaded."})
        return self._json(404, {"error": "not found"})

    def do_POST(self):
        if not self._authorized():
            return self._json(401, {"error": "unauthorized"})
        path = urlparse(self.path).path
        try:
            data = self._read()
            if path == "/api/atlas/dispatch":
                result = dispatch_local(data.get("operation"), data.get("payload", {}))
                status = {"succeeded": 200, "blocked": 409, "rejected": 422, "unimplemented": 501}.get(result["status"], 500)
                return self._json(status, result)
            if path == "/api/atlas/plan":
                operation = data.get("operation")
                if not isinstance(operation, str) or len(operation) > 128:
                    raise ValueError("operation must be a string of at most 128 characters")
                plan = plan_operation(operation, snapshot())
                return self._json(200 if plan["accepted"] else 422, plan)
            if path == "/api/atlas/io/decode":
                return self._json(200, decode_input(data.get("kind"), data.get("value"), data.get("media_type")))
            if path == "/api/atlas/io/encode":
                return self._json(200, encode_output(data.get("kind"), data.get("value"), data.get("media_type")))
            if path == "/api/atlas/io/validate":
                return self._json(200, validate_envelope(data))
            if path == "/api/atlas/io/envelope":
                return self._json(201, new_envelope(data.get("kind"), data.get("payload"),
                    project_id=data.get("project_id", "default"), source=data.get("source", "atlas"),
                    metadata=data.get("metadata")))
            if path == "/api/relay/validate":
                return self._json(200, validate_relay_graph(data))
            if path == "/api/airfoils/naca4":
                return self._json(200, naca4(data.get("designation", "0012"), data.get("points", 51)))
            if path == "/api/tcco/sha256":
                raw = json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()
                return self._json(200, {"algorithm": "SHA-256", "digest": hashlib.sha256(raw).hexdigest(),
                    "scope": "canonical JSON payload; not QC-LDPC or Reed-Solomon correction"})
            return self._json(404, {"error": "not found"})
        except (ValueError, TypeError, KeyError, json.JSONDecodeError) as exc:
            return self._json(400, {"error": str(exc)})

    def log_message(self, fmt, *args):
        print("%s - %s" % (self.address_string(), fmt % args))


def main():
    if HOST not in {"127.0.0.1", "::1", "localhost"} and len(TOKEN) < 32:
        raise SystemExit("Refusing non-loopback bind: GAIA_ATLAS_TOKEN must be at least 32 characters.")
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"GAIA Atlas 1.2.0 listening on http://{HOST}:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
