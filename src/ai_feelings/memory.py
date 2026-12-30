"""Transactional scope storage. History contains structured summaries only."""

import json
import logging
import sqlite3
import threading
from collections.abc import Iterator
from contextlib import contextmanager

from .appraisal import REACTIONS
from .model import Data, Event, Registry, identifier, number
from .personality import PRESETS, TRAITS

log = logging.getLogger(__name__)
Scope = tuple[str, str]


class StorageError(ValueError):
    """Incompatible configuration or corrupted persistent state."""


def encode(data: Data) -> str:
    return json.dumps(data, allow_nan=False, sort_keys=True, separators=(",", ":"))


def validate(data: Data, registry: Registry) -> None:
    """Check v1 records before projecting or overwriting them."""

    def require(ok: bool) -> None:
        if not ok:
            raise ValueError("invalid shape")

    def keys(value: Data, names: str) -> None:
        require(isinstance(value, dict) and set(value) == set(names.split()))

    def coords(value: Data) -> None:
        keys(value, "valence arousal dominance")
        for n in value.values():
            number(n, -1, 1)

    def known(name: str) -> None:
        require(name in registry or name in REACTIONS)

    require(isinstance(data, dict))
    p = data["profile"]
    keys(p, "name traits")
    require(p["name"] in PRESETS or p["name"] == "custom")
    require(isinstance(p["traits"], dict) and set(p["traits"]) == set(TRAITS))
    for x in p["traits"].values():
        number(x)
    history = data.get("history", [])
    traces = data.get("traces", {})
    long = data.get("long_term", {})
    require(
        isinstance(history, list)
        and len(history) <= 1000
        and isinstance(traces, dict)
        and isinstance(long, dict)
    )
    if "time" not in data:
        require(
            set(data) <= {"profile", "history", "long_term", "traces"}
            and not (history or traces or long)
        )
        return
    keys(
        data, "profile time dimensions traces history relationship long_term appraisals"
    )
    stamp = number(data["time"], 0, 1e12)
    coords(data["dimensions"])
    keys(data["relationship"], "familiarity warmth trust comfort patience caution")
    for v in data["relationship"].values():
        number(v)
    require(isinstance(data["appraisals"], list) and len(data["appraisals"]) <= 8)
    for a in data["appraisals"]:
        keys(
            a,
            "kind target intensity confidence relevance novelty expectation responsibility context prior_count significance",
        )
        number(a["significance"])
        number(a["prior_count"], 0, 10000)
        known(
            Event(
                **{
                    k: v
                    for k, v in a.items()
                    if k not in ("significance", "prior_count")
                }
            ).kind
        )
    for name, trace in traces.items():
        require(name in registry)
        keys(
            trace,
            "activation updated duration intensity previous confidence relevance decay_rate trigger context category memory_refs",
        )
        number(trace["activation"], 0, stamp)
        number(trace["updated"], trace["activation"], stamp)
        number(trace["duration"], 0, 1e12)
        number(trace["decay_rate"], 0, 2)
        for field in ("intensity", "previous", "confidence", "relevance"):
            number(trace[field])
        require(trace["category"] == registry[name].category)
        known(Event(trace["trigger"], context=trace["context"]).kind)
        require(
            isinstance(trace["memory_refs"], list) and len(trace["memory_refs"]) <= 4
        )
        for ref in trace["memory_refs"]:
            identifier(ref)
    for kind, item in long.items():
        known(kind)
        keys(item, "time importance count")
        number(item["time"], 0, stamp)
        number(item["importance"])
        number(item["count"], 1, 10000)
    for h in history:
        keys(h, "id time kinds dimensions importance relevance recovery")
        identifier(h["id"])
        number(h["time"], 0, stamp)
        number(h["importance"])
        number(h["relevance"])
        number(h["recovery"], 0, 1000)
        coords(h["dimensions"])
        require(isinstance(h["kinds"], list) and 1 <= len(h["kinds"]) <= 8)
        for kind in h["kinds"]:
            known(kind)


def repeated(data: Data, uid: str | None) -> bool:
    return uid is not None and any(h["id"] == uid for h in data.get("history", ()))


class Store:
    def __init__(
        self,
        path: str,
        limit: int,
        retention: float | None,
        max_scopes: int,
        registry: Registry,
    ):
        self.registry = registry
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
                columns = self.db.execute("PRAGMA table_info(scopes)").fetchall()
                if (
                    version == 0
                    and self.db.execute(
                        "SELECT 1 FROM sqlite_master WHERE type='table'"
                    ).fetchone()
                ):
                    raise StorageError(
                        "expected an empty database or compatible schema"
                    )
                if version == 0:
                    self.db.execute(
                        "CREATE TABLE scopes (owner TEXT, session TEXT, touched REAL, body TEXT NOT NULL, PRIMARY KEY(owner, session))"
                    )
                    self.db.execute("CREATE INDEX expiry ON scopes(touched)")
                    self.db.execute("PRAGMA user_version=1")
                elif version != 1 or [(c[1], c[2], c[5]) for c in columns] != [
                    ("owner", "TEXT", 1),
                    ("session", "TEXT", 2),
                    ("touched", "REAL", 0),
                    ("body", "TEXT", 0),
                ]:
                    raise StorageError("unsupported database schema")
        except Exception:
            self.close()
            raise

    @contextmanager
    def transaction(self) -> Iterator[None]:
        with self.lock, self.db:
            self.db.execute("BEGIN IMMEDIATE")
            yield

    def reset(self, key: Scope) -> None:
        for part in key:
            identifier(part)
        with self.transaction():
            self.db.execute("DELETE FROM scopes WHERE owner=? AND session=?", key)
        log.info("scope_deleted", extra={"operation": "delete"})

    def _load(self, body: str, now: float) -> Data:
        try:
            data: Data = json.loads(body)
            validate(data, self.registry)
        except (ValueError, TypeError, KeyError, RecursionError):
            raise StorageError(
                "incompatible state schema or emotion registry"
            ) from None
        cutoff = now - self.retention if self.retention is not None else -1
        history = data.get("history", [])
        if history and history[-1]["time"] <= cutoff:
            return {"profile": data["profile"]}
        if "time" not in data:
            return data
        history = [h for h in history[-self.limit :] if h["time"] > cutoff]
        data["history"] = history
        data["long_term"] = {
            k: v for k, v in data["long_term"].items() if v["time"] > cutoff
        }
        data["traces"] = {
            k: v for k, v in data["traces"].items() if v["updated"] > cutoff
        }
        ids = {h["id"] for h in history}
        for trace in data["traces"].values():
            trace["memory_refs"] = [ref for ref in trace["memory_refs"] if ref in ids]
        return data

    @contextmanager
    def edit(
        self, key: Scope, now: float, write: bool = True, uid: str | None = None
    ) -> Iterator[Data]:
        for part in key:
            identifier(part)
        with self.transaction():
            if self.retention is not None:
                self.db.execute(
                    "DELETE FROM scopes WHERE touched<=?", (now - self.retention,)
                )
            row = self.db.execute(
                "SELECT body,touched FROM scopes WHERE owner=? AND session=?", key
            ).fetchone()
            data = self._load(row[0], now) if row else {}
            if not write or repeated(data, uid):
                # Persist only pruning. The caller may project the returned copy.
                if row and (clean := encode(data)) != row[0]:
                    self.db.execute(
                        "UPDATE scopes SET body=? WHERE owner=? AND session=?",
                        (clean, *key),
                    )
                yield data
                return
            yield data
            if not data:
                self.db.execute("DELETE FROM scopes WHERE owner=? AND session=?", key)
                return
            if (
                not row
                and self.db.execute("SELECT count(*) FROM scopes").fetchone()[0]
                >= self.capacity
            ):
                raise OverflowError("scope capacity reached")
            touched = max(now, row[1] if row else now, data.get("time", 0))
            self.db.execute(
                "INSERT OR REPLACE INTO scopes VALUES (?,?,?,?)",
                (*key, touched, encode(data)),
            )

    def close(self) -> None:
        with self.lock:
            self.db.close()
