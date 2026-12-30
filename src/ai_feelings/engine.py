"""Public API. One engine can serve multiple isolated scopes."""

import time
import uuid
from collections.abc import Callable
from typing import Self

from .appraisal import REACTIONS, Classifier, Detector, interpret
from .behavior import recover, transition
from .guidance import guide
from .memory import Store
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
        audio = audio or Audio()
        uid = identifier(event_id) if event_id is not None else uuid.uuid4().hex
        raw: object = event if event is not None else audio.classification
        if raw is None:
            if not message.strip():
                if audio == Audio():
                    raise ValueError("missing input")
                raw = Event("neutral", "general")
            else:
                raw = (
                    self.classifier(message)
                    if self.classifier
                    else self.detector.detect(message)
                )
        items = raw if isinstance(raw, list) else [raw]
        if not 1 <= len(items) <= 8:
            raise ValueError("expected 1 to 8 events")
        events = [interpret(item, self.registry) for item in items]
        now = self._now()
        with self.store.edit((user_id, session_id), now) as s:
            now = max(now, s.get("time", 0))
            p = s.setdefault("profile", self.default)
            recovered = recover(s, now, p["traits"])
            if not any(h["id"] == uid for h in s.get("history", [])):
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

    def get_state(self, user_id: str, session_id: str = "default") -> Result:
        with self.store.edit((user_id, session_id), self._now(), False) as s:
            p = s.get("profile", self.default)
            recover(s, max(self._now(), s.get("time", 0)), p["traits"])
            return guide(s, p, self.registry, Audio(), self.tuning)

    def get_personality(self, user_id: str, session_id: str = "default") -> Data:
        with self.store.edit((user_id, session_id), self._now(), False) as s:
            p = s.get("profile", self.default)
            return {"name": p["name"], "traits": p["traits"].copy()}

    def set_personality(
        self, user_id: str, personality: str | Data, session_id: str = "default"
    ) -> None:
        with self.store.edit((user_id, session_id), self._now()) as s:
            s["profile"] = profile(personality)

    def export_user_data(self, user_id: str, session_id: str = "default") -> Data:
        with self.store.edit((user_id, session_id), self._now(), False) as s:
            if not s:
                return {}
            recover(
                s,
                max(self._now(), s.get("time", 0)),
                s.get("profile", self.default)["traits"],
            )
            history = s.get("history", [])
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
        with self.store.edit((user_id, session_id), self._now()) as s:
            s.clear()

    def close(self) -> None:
        self.store.close()

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *args: object) -> None:
        self.close()
