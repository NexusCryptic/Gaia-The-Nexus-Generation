"""Strict input normalization and output serialization for Atlas payloads."""
from __future__ import annotations
import base64, binascii, json, re
from urllib.parse import urlparse
from .contracts import canonical_json, digest

MAX_BYTES=2*1024*1024
ALLOWED_BINARY={"image/png","image/jpeg","image/webp","audio/wav","audio/mpeg","audio/ogg","video/mp4","video/webm","application/pdf","application/octet-stream"}

def decode_input(kind: str, value, media_type: str|None=None) -> dict:
    if kind=="text":
        if not isinstance(value,str): raise ValueError("text input must be a string")
        raw=value.encode("utf-8")
        if len(raw)>MAX_BYTES: raise ValueError("text input exceeds 2 MiB")
        return {"kind":"text","value":value,"bytes":len(raw),"sha256":__import__("hashlib").sha256(raw).hexdigest()}
    if kind=="json":
        raw=canonical_json(value)
        if len(raw)>MAX_BYTES: raise ValueError("JSON input exceeds 2 MiB")
        return {"kind":"json","value":value,"bytes":len(raw),"sha256":digest(value)}
    if kind=="binary":
        if media_type not in ALLOWED_BINARY: raise ValueError("unsupported media_type")
        if not isinstance(value,str) or len(value)>((MAX_BYTES+2)//3)*4: raise ValueError("invalid or oversized base64 input")
        try: raw=base64.b64decode(value,validate=True)
        except (binascii.Error,ValueError) as exc: raise ValueError("invalid base64 payload") from exc
        if len(raw)>MAX_BYTES: raise ValueError("binary input exceeds 2 MiB")
        return {"kind":"binary","media_type":media_type,"base64":base64.b64encode(raw).decode("ascii"),
                "bytes":len(raw),"sha256":__import__("hashlib").sha256(raw).hexdigest()}
    if kind=="reference":
        if not isinstance(value,str): raise ValueError("reference must be a URL string")
        parsed=urlparse(value)
        if parsed.scheme!="https" or not parsed.hostname or parsed.username or parsed.password:
            raise ValueError("only credential-free HTTPS references are accepted")
        return {"kind":"reference","uri":value,"media_type":media_type}
    raise ValueError("unsupported input kind")

def encode_output(kind: str, value, media_type: str|None=None) -> dict:
    if kind=="json":
        raw=canonical_json(value)
        if len(raw)>MAX_BYTES: raise ValueError("JSON output exceeds 2 MiB")
        return {"format":"json","content":json.loads(raw),"sha256":digest(value)}
    if kind=="text":
        if not isinstance(value,str): raise ValueError("text output must be a string")
        raw=value.encode("utf-8")
        if len(raw)>MAX_BYTES: raise ValueError("text output exceeds 2 MiB")
        return {"format":"text","content":value,"sha256":__import__("hashlib").sha256(raw).hexdigest()}
    if kind=="binary":
        if media_type not in ALLOWED_BINARY or not isinstance(value,str): raise ValueError("binary output requires allowed media_type and base64 string")
        decoded=decode_input("binary",value,media_type)
        return {"format":"base64","media_type":media_type,"content":decoded["base64"],
                "bytes":decoded["bytes"],"sha256":decoded["sha256"]}
    raise ValueError("unsupported output format")
