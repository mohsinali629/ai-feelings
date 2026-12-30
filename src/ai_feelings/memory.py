"""Transactional scope storage. History contains structured summaries only."""

import json
import logging
import sqlite3
import threading
from collections.abc import Iterator
from contextlib import contextmanager

from .model import Data, identifier, number

log = logging.getLogger(__name__)
Scope = tuple[str, str]


class Store:
    def __init__(self, path: str, limit: int, retention: float | None, max_scopes: int):
        if type(limit) is not int or type(max_scopes) is not int:
            raise ValueError("integer limits required")
        self.limit = int(number(limit, 1, 1000))
        self.capacity = int(number(max_scopes, 1, 100000))
        self.retention = None if retention is None else number(retention, 1, 315360000)
        self.lock = threading.RLock()
        self.db = sqlite3.connect(path, timeout=10, check_same_thread=False)
        try:
            self.db.execute("PRAGMA secure_delete=ON")
            with self.transaction():
                version = self.db.execute("PRAGMA user_version").fetchone()[0]
                if version == 0:
                    self.db.execute(
                        "CREATE TABLE scopes (owner TEXT, session TEXT, touched REAL, body TEXT NOT NULL, PRIMARY KEY(owner, session))"
                    )
                    self.db.execute("CREATE INDEX expiry ON scopes(touched)")
                    self.db.execute("PRAGMA user_version=1")
                elif version != 1:
                    raise ValueError("unsupported database schema")
        except Exception:
            self.close()
            raise

    @contextmanager
    def transaction(self) -> Iterator[None]:
        with self.lock, self.db:
            self.db.execute("BEGIN IMMEDIATE")
            yield

    @contextmanager
    def edit(self, key: Scope, now: float, write: bool = True) -> Iterator[Data]:
        for part in key:
            identifier(part)
        with self.transaction():
            if self.retention is not None:
                self.db.execute(
                    "DELETE FROM scopes WHERE touched<=?", (now - self.retention,)
                )
            row = self.db.execute(
                "SELECT body FROM scopes WHERE owner=? AND session=?", key
            ).fetchone()
            data = json.loads(row[0]) if row else {}
            if self.retention is not None and data:
                cutoff = now - self.retention
                old_lengths = tuple(
                    len(data.get(k, ())) for k in ("history", "long_term", "traces")
                )
                expired = data.get("time", now) <= cutoff
                if expired:
                    data = {"profile": data["profile"]} if "profile" in data else {}
                data["history"] = [
                    h for h in data.get("history", []) if h["time"] > cutoff
                ]
                data["long_term"] = {
                    k: v
                    for k, v in data.get("long_term", {}).items()
                    if v["time"] > cutoff
                }
                data["traces"] = {
                    k: v
                    for k, v in data.get("traces", {}).items()
                    if v["updated"] > cutoff
                }
                # Persist expiry even when the caller only reads a projection.
                lengths = (
                    len(data["history"]),
                    len(data["long_term"]),
                    len(data["traces"]),
                )
                if not write and row and (expired or lengths != old_lengths):
                    valid = {item["id"] for item in data["history"]}
                    for trace in data["traces"].values():
                        trace["memory_refs"] = [
                            ref for ref in trace["memory_refs"] if ref in valid
                        ]
                    clean = json.dumps(
                        data, allow_nan=False, sort_keys=True, separators=(",", ":")
                    )
                    if clean != row[0]:
                        self.db.execute(
                            "UPDATE scopes SET body=? WHERE owner=? AND session=?",
                            (clean, *key),
                        )
            yield data
            if not write:
                return
            if not data:
                self.db.execute("DELETE FROM scopes WHERE owner=? AND session=?", key)
                log.info("scope_deleted", extra={"operation": "delete"})
                return
            if (
                not row
                and self.db.execute("SELECT count(*) FROM scopes").fetchone()[0]
                >= self.capacity
            ):
                raise OverflowError("scope capacity reached")
            body = json.dumps(
                data, allow_nan=False, sort_keys=True, separators=(",", ":")
            )
            self.db.execute(
                "INSERT OR REPLACE INTO scopes VALUES (?,?,?,?)", (*key, now, body)
            )

    def close(self) -> None:
        with self.lock:
            self.db.close()
