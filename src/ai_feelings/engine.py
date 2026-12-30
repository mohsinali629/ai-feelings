"""Public API. One engine can serve multiple isolated scopes."""

import time
import uuid
from collections.abc import Callable
from dataclasses import replace
from typing import Self

from .appraisal import REACTIONS, Classifier, Detector, interpret
from .behavior import recover, transition
from .guidance import guide
from .memory import Store, repeated
from .model import Data, Event, Registry, Result, identifier, number
from .personality import profile
from .voice import Audio, Tuning


class EmotionalEngine:
    def __init__(
        self,
        personality: str | Data = "balanced",
        memory: str = "memory",
        *,
        path: str = "ai-feelings.sqlite3",
        history_limit: int = 100,
        retention: float | None = 2592000,
        max_scopes: int = 1000,
        clock: Callable[[], float] = time.time,
        classifier: Classifier | None = None,
        emotions: Data | None = None,
        language_packs: list[Data] | None = None,
        tuning: Tuning | None = None,
    ):
        if memory not in ("memory", "sqlite"):
            raise ValueError("unknown memory mode")
        if tuning is not None and not isinstance(tuning, Tuning):
            raise ValueError("expected Tuning")
        self.default = profile(personality)
        self.registry = Registry(emotions)
        if self.registry.keys() & REACTIONS.keys():
            raise ValueError("emotion name conflicts with an event kind")
        self.detector = Detector(language_packs)
        self.clock, self.classifier, self.tuning = clock, classifier, tuning or Tuning()
        self.store = Store(
            path if memory == "sqlite" else ":memory:",
            history_limit,
            retention,
            max_scopes,
            self.registry,
        )

    def _now(self) -> float:
        return number(self.clock(), 0, 1e12)

    def process(
        self,
        user_id: str,
        message: str = "",
        *,
        session_id: str = "default",
        event: Event | Data | list[Event | Data] | None = None,
        audio: Audio | None = None,
        event_id: str | None = None,
    ) -> Result:
        """Commit one finalized interaction. Replays within history return current state."""
        if not isinstance(message, str) or len(message) > 4096:
            raise ValueError("invalid message")
        if audio is not None and not isinstance(audio, Audio):
            raise ValueError("invalid audio")
        key = (identifier(user_id), identifier(session_id))
        now = self._now()
        supplied = audio is not None
        audio = audio or Audio()
        uid = identifier(event_id) if event_id is not None else uuid.uuid4().hex
        raw: object = event if event is not None else audio.classification
        if raw is None:
            if not message.strip():
                if not supplied:
                    raise ValueError("missing input")
                raw = Event("neutral", "general")
            else:
                if self.classifier and event_id is not None:
                    with self.store.edit(key, now, False) as previous:
                        if repeated(previous, uid):
                            return replace(self._project(previous, now), replayed=True)
                raw = (
                    self.classifier(message)
                    if self.classifier
                    else self.detector.detect(message)
                )
        items = raw if isinstance(raw, list) else [raw]
        if not 1 <= len(items) <= 8:
            raise ValueError("expected 1 to 8 events")
        events = [interpret(item, self.registry) for item in items]
        with self.store.edit(key, now, uid=uid) as s:
            if repeated(s, uid):
                return replace(self._project(s, now), replayed=True)
            now = max(now, s.get("time", 0))
            p = s.setdefault("profile", self.default)
            recovered = recover(s, now, p["traits"])
            transition(
                s,
                events,
                now,
                p["traits"],
                self.registry,
                uid,
                self.store.limit,
                recovered,
            )
            return guide(s, p, self.registry, audio, self.tuning)

    def _project(self, s: Data, now: float) -> Result:
        p = s.get("profile", self.default)
        recover(s, max(now, s.get("time", 0)), p["traits"])
        return guide(s, p, self.registry, Audio(), self.tuning, fresh=False)

    def get_state(self, user_id: str, session_id: str = "default") -> Result:
        now = self._now()
        with self.store.edit((user_id, session_id), now, False) as s:
            return self._project(s, now)

    def get_personality(self, user_id: str, session_id: str = "default") -> Data:
        with self.store.edit((user_id, session_id), self._now(), False) as s:
            p = s.get("profile", self.default)
            return {"name": p["name"], "traits": p["traits"].copy()}

    def set_personality(
        self, user_id: str, personality: str | Data, session_id: str = "default"
    ) -> Data:
        new = profile(personality)
        now = self._now()
        with self.store.edit((user_id, session_id), now) as s:
            if "time" in s:
                recover(s, max(now, s["time"]), s["profile"]["traits"])
                for name, x in s["traces"].items():
                    x["decay_rate"] = (
                        0.5 + new["traits"]["resilience"]
                    ) / self.registry[name].half_life
            s["profile"] = new
        return new

    def export_user_data(self, user_id: str, session_id: str = "default") -> Data:
        now = self._now()
        with self.store.edit((user_id, session_id), now, False) as s:
            if not s:
                return {}
            recover(
                s,
                max(now, s.get("time", 0)),
                s.get("profile", self.default)["traits"],
            )
            history = s.setdefault("history", [])
            s.setdefault("long_term", {})
            s.setdefault("appraisals", [])
            return dict(
                schema_version=1,
                **s,
                short_term=history[-5:],
                significant=[h for h in history if h["importance"] >= 0.5],
                recovery_history=[h for h in history if h["recovery"] > 0],
            )

    def forget_memories(self, user_id: str, session_id: str = "default") -> None:
        """Remove history and derived state, retaining the chosen personality."""
        with self.store.edit((user_id, session_id), self._now()) as s:
            p = s.get("profile")
            s.clear()
            if p:
                s["profile"] = p

    def reset(self, user_id: str, session_id: str = "default") -> None:
        self.store.reset((user_id, session_id))

    def close(self) -> None:
        self.store.close()

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *args: object) -> None:
        self.close()
