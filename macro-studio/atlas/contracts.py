"""Canonical Atlas I/O contracts. No provider operation is implied by validation."""
from __future__ import annotations
from datetime import datetime, timezone
from hashlib import sha256
from typing import Any
import json, re, uuid

KINDS = {"text", "json", "image", "audio", "video", "document", "scene", "airfoil", "event"}
STATES = {"received", "validated", "queued", "running", "succeeded", "failed", "cancelled"}
ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")

def canonical_json(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")

def digest(value: Any) -> str:
    return sha256(canonical_json(value)).hexdigest()

def new_envelope(kind: str, payload: Any, *, project_id: str = "default", source: str = "atlas", metadata: dict | None = None) -> dict:
    if kind not in KINDS:
        raise ValueError("unsupported payload kind")
    if not ID_RE.fullmatch(project_id):
        raise ValueError("invalid project_id")
    body = {"kind": kind, "payload": payload, "project_id": project_id,
            "source": source, "metadata": metadata or {}}
    return {"schema_version": "1.0", "event_id": str(uuid.uuid4()),
            "occurred_at": datetime.now(timezone.utc).isoformat(),
            "state": "received", "body": body, "sha256": digest(body)}

def validate_envelope(envelope: Any) -> dict:
    if not isinstance(envelope, dict) or envelope.get("schema_version") != "1.0":
        raise ValueError("invalid Atlas envelope/schema_version")
    if envelope.get("state") not in STATES:
        raise ValueError("invalid state")
    body = envelope.get("body")
    if not isinstance(body, dict) or body.get("kind") not in KINDS:
        raise ValueError("invalid body/kind")
    if not isinstance(body.get("project_id"), str) or not ID_RE.fullmatch(body["project_id"]):
        raise ValueError("invalid project_id")
    if not isinstance(body.get("metadata", {}), dict):
        raise ValueError("metadata must be an object")
    expected = digest(body)
    if envelope.get("sha256") != expected:
        raise ValueError("payload digest mismatch")
    return {"valid": True, "event_id": envelope.get("event_id"), "kind": body["kind"], "sha256": expected}
