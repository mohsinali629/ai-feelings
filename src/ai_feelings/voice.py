"""No media capture or playback. Hosts own turn detection and rendering."""

from collections.abc import Callable
from dataclasses import dataclass
from math import log2, log10
from typing import TYPE_CHECKING

from .model import Data, Event, Result, bounded, number

if TYPE_CHECKING:
    from .engine import EmotionalEngine


@dataclass(frozen=True)
class Audio:
    loudness: float = 0.5
    pitch_variation: float = 0.5
    speaking_rate: float = 0.5
    interruptions: int = 0
    silence_ms: int = 0
    classification: Event | None = None

    def __post_init__(self) -> None:
        for v in (self.loudness, self.pitch_variation, self.speaking_rate):
            number(v)
        for i in (self.interruptions, self.silence_ms):
            if type(i) is not int:
                raise ValueError("integer required")
            number(i, 0, 3600000)
        if self.classification is not None and not isinstance(
            self.classification, Event
        ):
            raise ValueError("invalid classification")


@dataclass(frozen=True)
class Tuning:
    pitch_span: float = 0.09
    speed_span: float = 0.12
    volume_span: float = 0.06
    pause_ms: float = 220
    laughter: bool = True
    sighs: bool = False

    def __post_init__(self) -> None:
        for x in (self.pitch_span, self.speed_span, self.volume_span):
            number(x, 0, 0.3)
        number(self.pause_ms, 50, 1000)
        if type(self.laughter) is not bool or type(self.sighs) is not bool:
            raise ValueError("invalid cue")


def recommend(expr: Data, signals: set[str], audio: Audio, tune: Tuning) -> Data:
    quiet = expr["tone"] in ("gentle", "composed", "professional", "reflective")
    playful = expr["tone"] == "playful"
    compatible = {
        "bright": ("joy", "excitement", "happiness", "enthusiasm"),
        "playful": ("amusement", "joy"),
        "warm": ("affection", "gratitude", "happiness", "satisfaction"),
    }
    shown = expr["expressed"]
    energy = max(
        (shown.get(k, 0.0) for k in compatible.get(expr["tone"], ())), default=0.0
    )
    hesitation = (
        bool(signals & {"sarcasm", "confusion"}) and shown.get("confusion", 0) >= 0.03
    )
    relief = bool(signals & {"reassurance", "relief"}) and shown.get("relief", 0) >= 0.1
    # Carry residual arousal into later delivery without mirroring aggression.
    pace = -0.6 - 0.3 * expr["intensity"] if quiet else energy
    pace += 0.12 * (audio.speaking_rate - 0.5)
    space = audio.interruptions > 0 or audio.silence_ms > 1200
    return {
        "style": expr["tone"],
        "pitch_multiplier": round(
            1 + tune.pitch_span * pace * (0.9 + 0.2 * audio.pitch_variation), 3
        ),
        "speed_multiplier": round(1 + tune.speed_span * pace, 3),
        "volume_multiplier": round(
            1
            - tune.volume_span * (0.8 if quiet else 0.2) * (0.8 + 0.4 * audio.loudness),
            3,
        ),
        "pause_ms": round(tune.pause_ms * (1 - 0.35 * pace) + 100 * space),
        "emphasis": "soft" if quiet else "animated" if energy > 0.3 else "light",
        "warmth": expr["warmth"],
        "excitement": energy,
        "hesitation": hesitation and expr["tone"] not in {"professional", "gentle"},
        "calmness": bounded(0.9 - energy),
        "laughter": tune.laughter
        and playful
        and "joke" in signals
        and shown.get("amusement", 0) >= 0.1,
        "sigh": tune.sighs
        and relief
        and not quiet
        and not signals & {"apology", "joke", "tease"},
        "turn_delay_ms": 450 if space else 180,
        "yield_floor": bool(audio.interruptions),
    }


def render_options(result: Result, backend: str = "text") -> Data:
    """Translate trusted guidance into provider fields. Never sends requests."""
    v = result.voice_guidance
    if backend == "google_tts":
        return {
            "pitch": round(12 * log2(v["pitch_multiplier"]), 3),
            "speaking_rate": v["speed_multiplier"],
            "volume_gain_db": round(20 * log10(v["volume_multiplier"]), 3),
        }
    style = f"Speak in a {v['style']} tone with {v['emphasis']} emphasis. Pause about {v['pause_ms']} ms between thoughts."
    if v["laughter"]:
        style += " A brief warm chuckle is optional."
    if v["sigh"]:
        style += " A soft relieved exhale is optional."
    if backend == "openai_realtime":
        return {
            "instructions": style,
            "audio": {"output": {"speed": v["speed_multiplier"]}},
        }
    if backend == "openai_speech":
        return {"instructions": style, "speed": v["speed_multiplier"]}
    return {"guidance": result.response_guidance + " " + style}


class VoiceSession:
    """One instance per authorized conversation. Call from a serialized host loop."""

    def __init__(
        self,
        engine: "EmotionalEngine",
        user_id: str,
        session_id: str,
        cancel: Callable[[], None],
    ):
        self.engine, self.user_id, self.session_id, self.cancel = (
            engine,
            user_id,
            session_id,
            cancel,
        )

    def receive(
        self,
        turn_id: str,
        transcript: str = "",
        *,
        final: bool = False,
        interrupted: bool = False,
        audio: Audio | None = None,
        event: Event | None = None,
    ) -> Result | None:
        if type(final) is not bool or type(interrupted) is not bool:
            raise ValueError("boolean turn flags required")
        if interrupted:
            self.cancel()
        if not final:
            return None
        return self.engine.process(
            self.user_id,
            transcript,
            session_id=self.session_id,
            event=event,
            audio=audio,
            event_id=turn_id,
        )
