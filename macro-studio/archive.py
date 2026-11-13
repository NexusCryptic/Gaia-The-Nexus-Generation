"""Local asset catalog with SHA-256 integrity receipts."""
from __future__ import annotations
import hashlib
import sqlite3
from pathlib import Path

def init_archive(db_path):
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(path) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS assets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            relative_path TEXT NOT NULL UNIQUE,
            sha256 TEXT NOT NULL,
            byte_size INTEGER NOT NULL,
            media_type TEXT NOT NULL DEFAULT 'application/octet-stream',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )""")

def register_asset(root, db_path, relative_path, media_type="application/octet-stream"):
    base = Path(root).resolve()
    candidate = (base / relative_path).resolve()
    if candidate == base or base not in candidate.parents:
        raise ValueError("Asset path must remain inside archive root.")
    if not candidate.is_file() or candidate.is_symlink():
        raise ValueError("Asset must be an existing regular file inside archive root.")
    digest = hashlib.sha256()
    size = 0
    with candidate.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            size += len(chunk)
            digest.update(chunk)
    record = (candidate.relative_to(base).as_posix(), digest.hexdigest(), size, media_type)
    with sqlite3.connect(db_path) as db:
        db.execute("""INSERT INTO assets(relative_path,sha256,byte_size,media_type)
                      VALUES(?,?,?,?) ON CONFLICT(relative_path) DO UPDATE SET
                      sha256=excluded.sha256, byte_size=excluded.byte_size,
                      media_type=excluded.media_type""", record)
    return {"relative_path": record[0], "sha256": record[1], "byte_size": size,
            "media_type": media_type}

def verify_asset(root, record):
    base = Path(root).resolve()
    candidate = (base / record["relative_path"]).resolve()
    if base not in candidate.parents or not candidate.is_file() or candidate.is_symlink():
        return {"valid": False, "reason": "missing_or_unsafe_path"}
    digest = hashlib.sha256(candidate.read_bytes()).hexdigest()
    return {"valid": digest == record["sha256"], "actual_sha256": digest}
