#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GAIA Macro Studio local-first foundation. Python standard library only."""
from __future__ import annotations

import json
import mimetypes
import os
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse
from uuid import uuid4
import re

import optics
import ecosystem_api

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
DB_PATH = Path(os.environ.get("GAIA_MACRO_DB", DATA_DIR / "macro_studio.sqlite3"))
HOST = "127.0.0.1"
PORT = int(os.environ.get("GAIA_MACRO_PORT", "8765"))
MAX_BODY = 64 * 1024

TAXONOMY = {
    "insect": ["butterfly", "moth", "bee", "beetle", "dragonfly"],
    "botanical": ["flower", "leaf", "moss", "fungus", "seed"],
    "mineral": ["crystal", "rock", "mineral texture"],
    "abstract": ["water droplet", "fabric", "surface detail"],
}

def database():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("""CREATE TABLE IF NOT EXISTS presets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE,
        scene_json TEXT NOT NULL,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    )""")
    conn.execute("""CREATE TABLE IF NOT EXISTS media_receipts (
        id TEXT PRIMARY KEY,
        receipt_json TEXT NOT NULL,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    )""")
    conn.commit()
    return conn

def validate_scene(payload):
    if not isinstance(payload, dict):
        raise ValueError("Scene must be a JSON object.")
    allowed = {
        "category": (str, 40), "subject": (str, 100), "environment": (str, 120),
        "lighting": (str, 80), "lens": (str, 80), "aperture": (str, 12),
        "magnification": (str, 20), "mood": (str, 80), "detail": (str, 240),
        "aspect_ratio": (str, 12),
    }
    clean = {}
    for key, (kind, limit) in allowed.items():
        value = payload.get(key, "")
        if not isinstance(value, kind):
            raise ValueError("Invalid field: " + key)
        value = value.strip()
        if len(value) > limit:
            raise ValueError("Field too long: " + key)
        clean[key] = value
    if clean["category"] and clean["category"] not in TAXONOMY:
        raise ValueError("Unknown subject category.")
    if clean["aspect_ratio"] and clean["aspect_ratio"] not in {"1:1", "4:3", "3:2", "16:9", "9:16"}:
        raise ValueError("Unsupported aspect ratio.")
    return clean

def compose_prompt(scene):
    s = validate_scene(scene)
    subject = s["subject"] or "a small natural subject"
    parts = [
        "High-fidelity macro nature photograph of " + subject + ".",
        "Environment: " + (s["environment"] or "natural setting") + ".",
        "Lighting: " + (s["lighting"] or "soft directional natural light") + ".",
        "Optics: " + (s["lens"] or "macro lens") + ", aperture " + (s["aperture"] or "f/5.6") + ".",
        "Magnification: " + (s["magnification"] or "life-size") + ".",
        "Visual mood: " + (s["mood"] or "naturalistic") + ".",
        "Detail priorities: " + (s["detail"] or "authentic surface texture, fine structure, realistic color") + ".",
        "Composition: controlled focus plane, coherent depth of field, clean subject separation, physically plausible lighting.",
        "Avoid: invented anatomy, text, watermarks, plastic-looking surfaces, excessive sharpening.",
    ]
    return " ".join(parts)

def list_presets():
    with database() as conn:
        rows = conn.execute("SELECT id,name,scene_json,created_at FROM presets ORDER BY id DESC").fetchall()
    return [{"id": r["id"], "name": r["name"], "scene": json.loads(r["scene_json"]), "created_at": r["created_at"]} for r in rows]

def save_preset(name, scene):
    if not isinstance(name, str) or not name.strip() or len(name.strip()) > 80:
        raise ValueError("Preset name must contain 1–80 characters.")
    clean = validate_scene(scene)
    with database() as conn:
        conn.execute("INSERT INTO presets(name,scene_json) VALUES(?,?)",
                     (name.strip(), json.dumps(clean, sort_keys=True)))
    return {"saved": True, "name": name.strip()}


def save_media_receipt(payload):
    if not isinstance(payload, dict) or payload.get("schema") != "gaia.media.receipt.v1":
        raise ValueError("Unsupported media receipt schema.")
    for key in ("source", "output"):
        item = payload.get(key)
        if not isinstance(item, dict):
            raise ValueError("Receipt requires " + key + " metadata.")
        if not re.fullmatch(r"[a-f0-9]{64}", str(item.get("sha256", "")), re.I):
            raise ValueError(key + " SHA-256 must be 64 hexadecimal characters.")
        if not isinstance(item.get("bytes"), (int, float)) or isinstance(item.get("bytes"), bool) or item["bytes"] < 0 or item["bytes"] > 536870912:
            raise ValueError(key + " byte count is outside the allowed range.")
        if not isinstance(item.get("name"), str) or len(item["name"]) > 240:
            raise ValueError(key + " filename is invalid.")
    if payload.get("operation") not in {"canvas-image-transform", "mediarecorder-trim"}:
        raise ValueError("Unsupported media operation.")
    encoded = json.dumps(payload, ensure_ascii=False, sort_keys=True)
    if len(encoded.encode("utf-8")) > MAX_BODY:
        raise ValueError("Media receipt exceeds the 64 KiB limit.")
    receipt_id = uuid4().hex
    with database() as conn:
        conn.execute("INSERT INTO media_receipts(id,receipt_json) VALUES(?,?)", (receipt_id, encoded))
    return {"saved": True, "id": receipt_id}

def list_media_receipts(limit=50):
    with database() as conn:
        rows = conn.execute("SELECT id,receipt_json,created_at FROM media_receipts ORDER BY created_at DESC,rowid DESC LIMIT ?", (max(1, min(int(limit), 100)),)).fetchall()
    return [{"id": r["id"], "receipt": json.loads(r["receipt_json"]), "created_at": r["created_at"]} for r in rows]

class Handler(BaseHTTPRequestHandler):
    server_version = "GAIA-Macro-Studio/0.1"

    def send_json(self, status, data):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def read_json(self):
        length = int(self.headers.get("Content-Length", "0"))
        if length < 1 or length > MAX_BODY:
            raise ValueError("Request body missing or exceeds 64 KiB.")
        try:
            return json.loads(self.rfile.read(length).decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValueError("Request body must be valid UTF-8 JSON.") from exc


    def send_static(self, root, relative):
        root = Path(root).resolve()
        target = (root / unquote(relative or "index.html")).resolve()
        if target != root and root not in target.parents:
            return self.send_json(403, {"error": "Path is outside the static asset root."})
        if target.is_dir():
            target = target / "index.html"
        if not target.is_file():
            return self.send_json(404, {"error": "Static asset not found."})
        body = target.read_bytes()
        content_type = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        if target.suffix in {".mjs", ".js"}:
            content_type = "text/javascript"
        self.send_response(200)
        self.send_header("Content-Type", content_type + ("; charset=utf-8" if content_type.startswith(("text/", "application/json")) else ""))
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        return self.wfile.write(body)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/health":
            return self.send_json(200, {"ok": True, "service": "gaia-macro-studio", "version": "0.1.0", "provider": "not_configured"})
        if path == "/api/ecosystem/status":
            return self.send_json(200, ecosystem_api.status())
        if path == "/api/presets":
            return self.send_json(200, {"presets": list_presets()})
        if path == "/api/media/receipts":
            return self.send_json(200, {"receipts": list_media_receipts()})
        static_mounts = {
            "/lattice/": ROOT / "lattice",
            "/ecosystem/": ROOT / "ecosystem",
            "/media/": ROOT / "media",
            "/golden-army/": ROOT / "golden-army",
            "/runtime/": ROOT.parent / "runtime",
        }
        for prefix, static_root in static_mounts.items():
            if path.startswith(prefix):
                return self.send_static(static_root, path[len(prefix):])
        if path in {"/", "/index.html"}:
            target = ROOT / "index.html"
            body = target.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            return self.wfile.write(body)
        return self.send_json(404, {"error": "Not found"})

    def do_POST(self):
        path = urlparse(self.path).path
        try:
            payload = self.read_json()
            if path.startswith("/api/ecosystem/openai/"):
                operation = path.rsplit("/", 1)[-1]
                return self.send_json(200, ecosystem_api.handle(operation, payload))
            if path == "/api/media/receipts":
                return self.send_json(201, save_media_receipt(payload))
            if path == "/api/compose":
                scene = validate_scene(payload)
                return self.send_json(200, {"prompt": compose_prompt(scene), "scene": scene, "generation": "not_configured"})
            if path == "/api/optics/estimate":
                dof = optics.macro_depth_of_field_mm(
                    payload.get("aperture_f_number"), payload.get("circle_of_confusion_mm"),
                    payload.get("magnification"))
                result = {
                    "depth_of_field_mm": dof,
                    "field_of_view_mm": optics.field_of_view_mm(
                        payload.get("sensor_width_mm"), payload.get("sensor_height_mm"),
                        payload.get("magnification")),
                    "model": "first_order_macro_approximation",
                    "limitations": "Pupil magnification, focus breathing, distortion, diffraction and lens design are not modeled."
                }
                if "subject_depth_mm" in payload:
                    result["focus_stack"] = optics.focus_stack_estimate(
                        payload.get("subject_depth_mm"), dof, payload.get("overlap", 0.25))
                if "from_f_number" in payload and "to_f_number" in payload:
                    result["exposure_compensation_stops"] = optics.exposure_compensation_stops(
                        payload.get("from_f_number"), payload.get("to_f_number"))
                return self.send_json(200, result)
            if path == "/api/presets":
                result = save_preset(payload.get("name"), payload.get("scene"))
                return self.send_json(201, result)
            return self.send_json(404, {"error": "Not found"})
        except sqlite3.IntegrityError:
            return self.send_json(409, {"error": "A preset with that name already exists."})
        except (ValueError, TypeError) as exc:
            return self.send_json(400, {"error": str(exc)})
        except RuntimeError as exc:
            return self.send_json(502, {"error": str(exc)})

    def log_message(self, fmt, *args):
        print("[macro-studio] " + (fmt % args))

def main():
    database().close()
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print("GAIA Macro Studio 0.1.0")
    print("Listening at http://%s:%s/ (loopback only)" % (HOST, PORT))
    print("Database: %s" % DB_PATH)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping GAIA Macro Studio.")
    finally:
        server.server_close()

if __name__ == "__main__":
    main()

# The Architect / Nexus / Cryptic News LLC / The Nexus Generation: GaiaSSoul
