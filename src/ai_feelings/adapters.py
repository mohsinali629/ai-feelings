"""Common single-principal configuration and validation for local services."""

import os

from .engine import EmotionalEngine
from .model import Data, Event
from .voice import Audio

OWNER = "local"


def local_engine(*, demo: bool = False) -> EmotionalEngine:
    path = None if demo else os.getenv("AI_FEELINGS_DB")
    return EmotionalEngine(memory="sqlite", path=path) if path else EmotionalEngine()


def interact(engine: EmotionalEngine, data: Data) -> Data:
    if data.keys() - {"message", "event", "audio", "event_id"}:
        raise ValueError("unexpected field")
    if "audio" in data:
        if type(data["audio"]) is not dict:
            raise ValueError("invalid audio")
        fields = data["audio"].copy()
        try:
            if "classification" in fields:
                fields["classification"] = Event(**fields["classification"])
            data = {**data, "audio": Audio(**fields)}
        except TypeError:
            raise ValueError("invalid audio fields") from None
    return engine.process(OWNER, **data).to_dict()
