"""Allowlisted native Atlas dispatch for implemented local operations only."""
from __future__ import annotations

from typing import Any

from .contracts import digest, new_envelope, validate_envelope
from .dependencies import plan_operation
from .io import decode_input, encode_output
from .registry import snapshot
from .relay_airfoils import naca4, validate_relay_graph


def dispatch_local(operation: str, payload: dict[str, Any]) -> dict[str, Any]:
    """Execute a narrow allowlist after dependency planning; never eval or import user code."""
    if not isinstance(payload, dict):
        raise ValueError("dispatch payload must be an object")
    registry = snapshot()
    plan = plan_operation(operation, registry)
    if not plan["accepted"]:
        return {"status": "rejected", "plan": plan}
    if not plan["executable"]:
        return {"status": "blocked", "plan": plan}

    if operation == "ingest.envelope":
        result = new_envelope(payload.get("kind"), payload.get("payload"),
            project_id=payload.get("project_id", "default"),
            source=payload.get("source", "atlas"), metadata=payload.get("metadata"))
    elif operation == "ingest.validate":
        result = validate_envelope(payload.get("envelope"))
    elif operation == "asset.digest":
        result = {"algorithm": "SHA-256", "digest": digest(payload.get("value"))}
    elif operation == "io.decode":
        result = decode_input(payload.get("kind"), payload.get("value"), payload.get("media_type"))
    elif operation == "io.encode":
        result = encode_output(payload.get("kind"), payload.get("value"), payload.get("media_type"))
    elif operation == "airfoil.naca4":
        result = naca4(payload.get("designation", "0012"), payload.get("points", 51))
    elif operation == "relay.validate":
        result = validate_relay_graph(payload)
    elif operation == "webtv.manifest":
        result = {"name": "GAIA WebTV OS", "short_name": "GAIA TV",
                  "start_url": "/webtv/", "display": "standalone"}
    elif operation == "webtv.playlist":
        result = {"items": [], "note": "Only user-authorized media sources may be added."}
    elif operation == "capabilities.list":
        result = registry
    else:
        return {"status": "unimplemented", "operation": operation,
                "reason": "Capability is declared but has no native local executor.",
                "plan": plan}
    return {"status": "succeeded", "operation": operation, "plan": plan, "result": result}
