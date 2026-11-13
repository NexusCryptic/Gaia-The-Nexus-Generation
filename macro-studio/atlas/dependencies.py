"""Native capability dependency graph and fail-closed operation planner.

A configured endpoint is not considered operational until a real adapter and
health/contract check exist. Planning never executes provider code.
"""
from __future__ import annotations

from collections import defaultdict, deque
from typing import Any

DEPENDENCIES: dict[str, tuple[str, ...]] = {
    "atlas": (),
    "tcco": ("atlas",),
    "macro_image_studio": ("atlas",),
    "omniaudio_ava": ("atlas",),
    "abracadabra_grimoire": ("atlas", "macro_image_studio", "omniaudio_ava", "tcco"),
    "webtv_os": ("atlas",),
    "relay_airfoils": ("atlas",),
    "github": ("atlas",),
}

# Exact matches precede prefixes so Atlas-owned validation stays in Atlas,
# while creative scene operations route to Grimoire.
OPERATION_OWNER = {
    "scene.validate": "atlas", "asset.digest": "atlas", "capabilities.list": "atlas",
    "ingest.": "atlas", "scene.": "abracadabra_grimoire",
    "image.": "macro_image_studio", "audio.": "omniaudio_ava",
    "integrity.": "tcco", "codec.": "tcco", "telemetry.": "tcco",
    "webtv.": "webtv_os", "airfoil.": "relay_airfoils",
    "relay.": "relay_airfoils", "repository.": "github",
    "source.": "github", "pull_request.": "github", "actions.": "github",
}

# Only operations that actually need the additional integrity subsystem
# inherit it. Basic local NACA geometry remains independently usable.
OPERATION_DEPENDENCIES = {
    "relay.envelope": ("tcco",),
}

LOCAL_EXECUTORS = {"atlas", "webtv_os", "relay_airfoils"}
REMOTE_ADAPTERS: set[str] = set()  # Register only implemented, tested adapters.


def validate_graph(graph: dict[str, tuple[str, ...]] | None = None) -> dict[str, Any]:
    graph = DEPENDENCIES if graph is None else graph
    nodes = set(graph)
    unknown = sorted({dep for deps in graph.values() for dep in deps if dep not in nodes})
    if unknown:
        return {"valid": False, "error": "unknown dependencies", "unknown": unknown}
    indegree = {node: len(graph[node]) for node in nodes}
    outgoing: dict[str, list[str]] = defaultdict(list)
    for node, deps in graph.items():
        for dep in deps:
            outgoing[dep].append(node)
    queue = deque(sorted(node for node, degree in indegree.items() if degree == 0))
    order = []
    while queue:
        node = queue.popleft()
        order.append(node)
        for child in sorted(outgoing[node]):
            indegree[child] -= 1
            if indegree[child] == 0:
                queue.append(child)
    if len(order) != len(nodes):
        return {"valid": False, "error": "dependency cycle", "cycle_nodes": sorted(nodes - set(order))}
    return {"valid": True, "topological_order": order, "edges": [
        {"from": dep, "to": node} for node, deps in sorted(graph.items()) for dep in deps
    ]}


def dependency_snapshot(registry: dict[str, Any]) -> dict[str, Any]:
    providers = {item["provider"]: item for item in registry.get("providers", [])}
    graph_check = validate_graph()
    states: dict[str, str] = {}
    rows = []
    for provider in graph_check.get("topological_order", []):
        source = providers.get(provider, {})
        base_state = source.get("state", "missing")
        deps = list(DEPENDENCIES[provider])
        blocked_by = [dep for dep in deps if states.get(dep) != "ready"]
        if provider in LOCAL_EXECUTORS and base_state == "local" and not blocked_by:
            state = "ready"
        elif provider in REMOTE_ADAPTERS and base_state == "configured" and not blocked_by:
            state = "ready"
        elif blocked_by:
            state = "blocked"
        elif base_state == "configured":
            state = "configured_unverified"
        else:
            state = "discovered"
        states[provider] = state
        rows.append({
            "provider": provider, "state": state, "depends_on": deps,
            "blocked_by": blocked_by,
            "adapter_implemented": provider in LOCAL_EXECUTORS or provider in REMOTE_ADAPTERS,
            "endpoint_configured": bool(source.get("endpoint_configured", False)),
        })
    return {"valid_graph": graph_check["valid"], "providers": rows,
            "policy": "Fail closed: configured endpoints remain unverified until a tested adapter is registered."}


def plan_operation(operation: str, registry: dict[str, Any]) -> dict[str, Any]:
    owner = OPERATION_OWNER.get(operation)
    if owner is None:
        owner = next((provider for prefix, provider in OPERATION_OWNER.items()
                      if operation.startswith(prefix) and prefix.endswith(".")), None)
    if owner is None:
        return {"accepted": False, "executable": False, "operation": operation,
                "reason": "operation has no registered owner"}
    snapshot = dependency_snapshot(registry)
    status = {row["provider"]: row for row in snapshot["providers"]}
    required = [owner, *DEPENDENCIES[owner], *OPERATION_DEPENDENCIES.get(operation, ())]
    # Preserve order while removing duplicate requirements.
    required = list(dict.fromkeys(required))
    blocked_by = [provider for provider in required if status.get(provider, {}).get("state") != "ready"]
    target = status.get(owner, {})
    return {
        "accepted": True, "executable": not blocked_by, "operation": operation,
        "owner": owner, "state": target.get("state", "missing"),
        "dependency_chain": required, "blocked_by": blocked_by,
        "reason": None if not blocked_by else "provider or one of its dependencies is not operational",
        "execution": "not_started",
    }
