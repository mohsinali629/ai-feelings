"""Stable style presets. Values are assistant preferences."""

from .model import Data, number

TRAITS = [
    "openness",
    "conscientiousness",
    "extraversion",
    "agreeableness",
    "sensitivity",
    "patience",
    "confidence",
    "humor",
    "empathy",
    "assertiveness",
    "expressiveness",
    "forgiveness",
    "resilience",
    "optimism",
    "formality",
    "adaptability",
]
PRESETS: dict[str, dict[str, float]] = {
    "balanced": {},
    "friendly": {"agreeableness": 0.9, "extraversion": 0.8, "optimism": 0.7},
    "sensitive": {
        "sensitivity": 0.95,
        "resilience": 0.25,
        "expressiveness": 0.8,
        "empathy": 0.85,
    },
    "calm": {"patience": 0.9, "resilience": 0.9, "expressiveness": 0.25},
    "professional": {
        "formality": 1,
        "conscientiousness": 0.95,
        "expressiveness": 0.25,
        "humor": 0.1,
    },
    "cheerful": {"optimism": 1, "expressiveness": 0.85, "extraversion": 0.9},
    "introverted": {"extraversion": 0.15, "expressiveness": 0.35},
    "extroverted": {"extraversion": 0.95, "expressiveness": 0.85},
    "humorous": {"humor": 1, "formality": 0.2, "adaptability": 0.9},
    "confident": {"confidence": 1, "assertiveness": 0.9, "resilience": 0.85},
    "caring": {"empathy": 1, "agreeableness": 0.95, "forgiveness": 0.85},
    "serious": {"humor": 0, "formality": 0.8, "conscientiousness": 0.9},
    "patient": {"patience": 1, "forgiveness": 0.9, "resilience": 0.8},
    "playful": {
        "humor": 0.95,
        "openness": 0.9,
        "expressiveness": 0.95,
        "formality": 0.1,
    },
}


def profile(config: str | Data) -> Data:
    if isinstance(config, str) and config in PRESETS:
        return {
            "name": config,
            "traits": {**dict.fromkeys(TRAITS, 0.5), **PRESETS[config]},
        }
    if type(config) is not dict or config.keys() - set(TRAITS):
        raise ValueError("unknown personality or trait")
    return {"name": "custom", "traits": {t: number(config.get(t, 0.5)) for t in TRAITS}}
