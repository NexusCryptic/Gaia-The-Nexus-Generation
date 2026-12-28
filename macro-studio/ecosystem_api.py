#!/usr/bin/env python3
"""Server-side OpenAI adapter for the GAIA ecosystem workbench.

Uses only Python's standard library. OPENAI_API_KEY must be supplied by the
service environment; it is never returned to or embedded in the browser.
"""
from __future__ import annotations
import base64
import json
import os
import re
import urllib.error
import urllib.request

TEXT_MODEL = os.environ.get("OPENAI_ECOSYSTEM_MODEL", "gpt-6-luna")
IMAGE_MODEL = os.environ.get("OPENAI_IMAGE_MODEL", "gpt-image-1")
SPEECH_MODEL = os.environ.get("OPENAI_SPEECH_MODEL", "gpt-4o-mini-tts")
SYSTEM = (
    "You are GAIA's scientific ecosystem analyst. Be concise, distinguish "
    "observations from hypotheses, and use only the supplied simulation state. "
    "This is an artificial toy ecosystem, not a validated ecological model."
)

def status():
    return {
        "provider": "openai",
        "configured": bool(os.environ.get("OPENAI_API_KEY", "").strip()),
        "text_model": TEXT_MODEL,
        "image_model": IMAGE_MODEL,
        "speech_model": SPEECH_MODEL,
        "key_location": "server_environment_only",
    }

def _call(path, payload, timeout=90):
    key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not key:
        raise RuntimeError("OPENAI_API_KEY is not configured in the Macro Studio server environment.")
    body = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        "https://api.openai.com/v1/" + path.lstrip("/"),
        data=body,
        headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = response.read()
            return response.headers.get("Content-Type", ""), raw
    except urllib.error.HTTPError as exc:
        detail = exc.read(4096).decode("utf-8", "replace")
        try:
            message = json.loads(detail).get("error", {}).get("message", detail)
        except Exception:
            message = detail
        raise RuntimeError("OpenAI API HTTP %s: %s" % (exc.code, str(message)[:700])) from exc
    except urllib.error.URLError as exc:
        raise RuntimeError("OpenAI API connection failed: " + str(exc.reason)) from exc

def _response_text(data):
    pieces = []
    for item in data.get("output", []):
        if item.get("type") == "message":
            for part in item.get("content", []):
                if part.get("type") in ("output_text", "text") and isinstance(part.get("text"), str):
                    pieces.append(part["text"])
    text = "\n".join(pieces).strip()
    if not text:
        raise RuntimeError("OpenAI returned no output text.")
    return text

def _generate(prompt, json_mode=False, max_tokens=700):
    payload = {
        "model": TEXT_MODEL,
        "instructions": SYSTEM,
        "input": prompt,
        "max_output_tokens": max_tokens,
    }
    if json_mode:
        payload["text"] = {"format": {"type": "json_object"}}
    _, raw = _call("responses", payload)
    data = json.loads(raw.decode("utf-8"))
    text = _response_text(data)
    if json_mode:
        try:
            return json.loads(text)
        except json.JSONDecodeError as exc:
            raise RuntimeError("OpenAI response was not valid JSON.") from exc
    return text

def _context(payload):
    stats = payload.get("stats", {})
    logs = payload.get("logs", [])
    if not isinstance(stats, dict) or not isinstance(logs, list):
        raise ValueError("Simulation stats and logs have invalid types.")
    safe_stats = {k: max(0, min(100000, int(v))) for k, v in stats.items()
                  if k in ("plant", "herbivore", "carnivore") and isinstance(v, (int, float))}
    safe_logs = [str(x)[:240] for x in logs[:8]]
    return "SIMULATION STATE: " + json.dumps(safe_stats) + "\nRECENT EVENTS: " + json.dumps(safe_logs)

def handle(operation, payload):
    if not isinstance(payload, dict):
        raise ValueError("Request must be a JSON object.")
    if operation == "status":
        return status()
    if operation in ("text", "report", "prophecy"):
        question = str(payload.get("question", ""))[:1200]
        context = _context(payload)
        if operation == "report":
            prompt = "Write a concise scientific ecosystem report. Cover population balance, plausible pressures, uncertainty, and one observation to monitor. " + context
        elif operation == "prophecy":
            prompt = "Give a two-sentence conditional projection for the near future. Explicitly frame it as a scenario, not a certainty. " + context
        else:
            if not question.strip():
                raise ValueError("A question is required.")
            prompt = "Answer this user question using the simulation context only: " + question + "\n" + context
        return {"provider": "openai", "model": TEXT_MODEL, "text": _generate(prompt)}
    if operation == "event":
        context = _context(payload)
        result = _generate(
            "Propose one fictional environmental event for this toy ecosystem. Return JSON only with "
            "eventName (string), description (string), plantGrowthModifier (number 0.1..3.0), "
            "animalDecayModifier (number 0.5..2.0). " + context,
            json_mode=True, max_tokens=350,
        )
        name = str(result.get("eventName", "Environmental shift"))[:80]
        description = str(result.get("description", ""))[:400]
        try:
            plant = float(result.get("plantGrowthModifier"))
            decay = float(result.get("animalDecayModifier"))
        except (TypeError, ValueError):
            raise RuntimeError("Event response contained invalid modifiers.")
        if not (0.1 <= plant <= 3.0 and 0.5 <= decay <= 2.0):
            raise RuntimeError("Event modifiers failed safety bounds.")
        return {"provider": "openai", "eventName": name, "description": description,
                "plantGrowthModifier": plant, "animalDecayModifier": decay}
    if operation == "evolution":
        species = payload.get("species", "herbivore")
        if species not in ("herbivore", "carnivore"):
            raise ValueError("Species must be herbivore or carnivore.")
        current_name = str(payload.get("currentName", species))[:80]
        result = _generate(
            "Propose a fictional adaptation for species " + current_name + ". Return JSON only with "
            "newName (string), newColor (hex color #RRGGBB), speedMultiplier (number 0.5..2.5), "
            "description (one sentence). Keep the adaptation within the toy simulator's rules.",
            json_mode=True, max_tokens=350,
        )
        color = str(result.get("newColor", ""))
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
            raise RuntimeError("Evolution color failed hex validation.")
        speed = float(result.get("speedMultiplier", 1))
        if not 0.5 <= speed <= 2.5:
            raise RuntimeError("Evolution speed failed safety bounds.")
        return {"provider": "openai", "species": species,
                "newName": str(result.get("newName", "Adapted " + species))[:80],
                "newColor": color, "speedMultiplier": speed,
                "description": str(result.get("description", ""))[:400]}
    if operation == "speech":
        text = str(payload.get("text", ""))[:3500].strip()
        if not text:
            raise ValueError("Speech text is required.")
        _, raw = _call("audio/speech", {
            "model": SPEECH_MODEL, "voice": "coral",
            "input": "Speak calmly and clearly: " + text,
            "response_format": "mp3",
        }, timeout=120)
        return {"provider": "openai", "mimeType": "audio/mpeg",
                "audioBase64": base64.b64encode(raw).decode("ascii")}
    if operation == "image":
        prompt = str(payload.get("prompt", ""))[:1800].strip()
        if not prompt:
            raise ValueError("Image prompt is required.")
        _, raw = _call("images/generations", {
            "model": IMAGE_MODEL, "prompt": prompt, "size": "1024x1024",
        }, timeout=180)
        data = json.loads(raw.decode("utf-8"))
        encoded = data.get("data", [{}])[0].get("b64_json")
        if not encoded:
            raise RuntimeError("Image response did not include base64 image data.")
        return {"provider": "openai", "mimeType": "image/png", "imageBase64": encoded}
    raise ValueError("Unsupported ecosystem OpenAI operation.")
