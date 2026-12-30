"""Validated public vocabulary and simulation data."""

import json
import math
import re
from dataclasses import asdict, dataclass
from typing import Any

Data = dict[str, Any]


def number(value: float, low: float = 0, high: float = 1) -> float:
    if (
        type(value) not in (int, float)
        or not low <= value <= high
        or not math.isfinite(value)
    ):
        raise ValueError(f"expected number in [{low}, {high}]")
    return value


def identifier(value: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[a-zA-Z0-9_.:@-]{1,96}", value):
        raise ValueError("invalid identifier")
    return value


def bounded(value: float) -> float:
    return round(min(1, max(0.0, value)), 6)


@dataclass(frozen=True)
class Emotion:
    valence: float
    arousal: float
    dominance: float
    half_life: float = 240
    category: str = "emotion"

    def __post_init__(self) -> None:
        for x in (self.valence, self.arousal, self.dominance):
            number(x, -1, 1)
        number(self.half_life, 1, 604800)
        if self.category not in ("emotion", "attitude", "cognitive", "experience"):
            raise ValueError("invalid category")


class Registry(dict[str, Emotion]):
    """Configure trusted extensions before creating a state store."""

    def __init__(self, extra: Data | None = None):
        super().__init__()

        def group(
            names: str, v: float, a: float, d: float, h: int = 240, k: str = "emotion"
        ) -> None:
            for name in names.split():
                self[name] = Emotion(v, a, d, h, k)

        group("happiness joy pride enthusiasm", 0.85, 0.55, 0.55)
        group("excitement amusement", 0.8, 0.85, 0.35, 120)
        group("gratitude affection admiration", 0.75, 0.2, 0.25, 420)
        group("satisfaction contentment relief calmness", 0.6, -0.55, 0.5, 330)
        group("hope", 0.5, 0.25, 0.1)
        group(
            "sadness disappointment hurt regret discouragement", -0.7, -0.45, -0.4, 480
        )
        group("anger frustration irritation disgust", -0.8, 0.75, 0.2, 200)
        group("anxiety fear nervousness", -0.65, 0.8, -0.75, 270)
        group("embarrassment guilt shame awkwardness", -0.5, 0.35, -0.55)
        group(
            "empathy sympathy concern compassion", -0.12, -0.15, 0.15, 300, "experience"
        )
        group("surprise", 0.05, 0.85, -0.2, 60)
        group("trust respect", 0.55, -0.15, 0.4, 900, "attitude")
        group("distrust caution", -0.35, 0.4, -0.1, 600, "attitude")
        group("curiosity", 0.3, 0.3, 0.2, 180, "cognitive")
        group("confusion", -0.2, 0.25, -0.4, 150, "cognitive")
        group("nostalgia", 0.25, -0.25, 0, 300, "experience")
        group("conflicting_emotions emotional_neutrality", 0, 0, 0, 120, "experience")
        if extra is not None:
            if type(extra) is not dict or len(extra) > 32:
                raise ValueError("invalid emotion extensions")
            for name, params in extra.items():
                if (
                    not re.fullmatch("[a-z][a-z_]{0,31}", identifier(name))
                    or name in self
                    or type(params) is not dict
                ):
                    raise ValueError("invalid custom emotion")
                try:
                    self[name] = Emotion(**params)
                except TypeError as e:
                    raise ValueError("invalid emotion definition") from e


@dataclass(frozen=True)
class Event:
    kind: str
    target: str = "assistant"
    intensity: float = 0.7
    confidence: float = 1.0
    relevance: float = 1.0
    novelty: float = 0.5
    expectation: float = 0.5
    responsibility: float = 0.5
    context: str = "general"

    def __post_init__(self) -> None:
        identifier(self.kind)
        if self.target not in ("assistant", "user", "other", "general"):
            raise ValueError("unknown target")
        if self.context not in (
            "general",
            "professional",
            "playful",
            "support",
            "quoted",
        ):
            raise ValueError("unknown context")
        for x in (
            self.intensity,
            self.confidence,
            self.relevance,
            self.novelty,
            self.expectation,
            self.responsibility,
        ):
            number(x)


@dataclass(frozen=True)
class Result:
    emotions: dict[str, float]
    mood: str
    dimensions: dict[str, float]
    response_guidance: str
    voice_guidance: Data
    expression: Data
    traces: Data
    relationship: dict[str, float]
    appraisals: list[Data]
    personality: str
    replayed: bool = False

    def to_dict(self) -> Data:
        return {"schema_version": 1, **asdict(self)}

    def to_json(self) -> str:
        return json.dumps(
            self.to_dict(), ensure_ascii=False, sort_keys=True, allow_nan=False
        )
