"""Airfoil geometry plus a separate, validated relay graph for Atlas transport."""
from __future__ import annotations
import math, re

def naca4(code: str, points: int = 51) -> dict:
    if not isinstance(code, str) or not re.fullmatch(r"\d{4}", code):
        raise ValueError("NACA designation must be exactly four digits")
    if not isinstance(points, int) or isinstance(points, bool) or not 11 <= points <= 501:
        raise ValueError("points must be an integer from 11 to 501")
    m, p, t = int(code[0])/100, int(code[1])/10, int(code[2:])/100
    coords = []
    for i in range(points):
        x = 0.5 * (1 - math.cos(math.pi * i/(points-1)))
        yt = 5*t*(0.2969*math.sqrt(x)-0.1260*x-0.3516*x*x+0.2843*x**3-0.1015*x**4)
        if m == 0 or p == 0:
            yc, dy = 0.0, 0.0
        elif x < p:
            yc = m/(p*p)*(2*p*x-x*x); dy = 2*m/(p*p)*(p-x)
        else:
            yc = m/((1-p)**2)*((1-2*p)+2*p*x-x*x); dy = 2*m/((1-p)**2)*(p-x)
        theta = math.atan(dy)
        coords.append({"x":x,"upper":{"x":x-yt*math.sin(theta),"y":yc+yt*math.cos(theta)},
                       "lower":{"x":x+yt*math.sin(theta),"y":yc-yt*math.cos(theta)}})
    return {"model":"NACA-4-digit","designation":code,"points":coords,
            "assumptions":["idealized 2D section","not CFD","not a structural or flight-safety certification"]}

def validate_relay_graph(graph: dict) -> dict:
    if not isinstance(graph, dict) or not isinstance(graph.get("nodes"), list) or not isinstance(graph.get("edges"), list):
        raise ValueError("relay graph requires nodes and edges arrays")
    ids = [n.get("id") for n in graph["nodes"] if isinstance(n, dict)]
    if len(ids) != len(graph["nodes"]) or any(not isinstance(i,str) or not i for i in ids) or len(ids) != len(set(ids)):
        raise ValueError("relay node IDs must be unique non-empty strings")
    known = set(ids); normalized=[]
    for edge in graph["edges"]:
        if not isinstance(edge,dict) or edge.get("from") not in known or edge.get("to") not in known:
            raise ValueError("relay edge references an unknown node")
        if edge["from"] == edge["to"]: raise ValueError("self-relay is not allowed")
        normalized.append({"from":edge["from"],"to":edge["to"]})
    return {"valid":True,"node_count":len(ids),"edge_count":len(normalized),"edges":normalized,
            "routing":"directed graph; cycle policy is application-defined"}
