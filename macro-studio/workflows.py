"""Workflow graph validation and deterministic planning; never executes user code."""
from __future__ import annotations

def validate_workflow(workflow):
    if not isinstance(workflow, dict) or not isinstance(workflow.get("nodes"), list) or not isinstance(workflow.get("edges", []), list):
        raise ValueError("Workflow requires nodes and edges arrays.")
    nodes = workflow["nodes"]
    ids = [n.get("id") for n in nodes if isinstance(n, dict)]
    if len(ids) != len(nodes) or any(not isinstance(i, str) or not i for i in ids):
        raise ValueError("Every node requires a non-empty string id.")
    if len(set(ids)) != len(ids):
        raise ValueError("Node ids must be unique.")
    known = set(ids)
    graph = {i: [] for i in ids}
    indegree = {i: 0 for i in ids}
    for edge in workflow.get("edges", []):
        if not isinstance(edge, dict):
            raise ValueError("Edges must be objects.")
        source, target = edge.get("from"), edge.get("to")
        if source not in known or target not in known:
            raise ValueError("Edge references an unknown node.")
        graph[source].append(target)
        indegree[target] += 1
    ready = sorted(i for i, degree in indegree.items() if degree == 0)
    order = []
    while ready:
        current = ready.pop(0)
        order.append(current)
        for target in sorted(graph[current]):
            indegree[target] -= 1
            if indegree[target] == 0:
                ready.append(target)
                ready.sort()
    if len(order) != len(ids):
        raise ValueError("Workflow contains a directed cycle.")
    return {"valid": True, "order": order, "execution": "not_started"}

def plan_workflow(workflow):
    result = validate_workflow(workflow)
    by_id = {node["id"]: node for node in workflow["nodes"]}
    return {"valid": True, "steps": [by_id[node_id] for node_id in result["order"]],
            "execution": "not_started", "requires_runtime_adapters": True}
