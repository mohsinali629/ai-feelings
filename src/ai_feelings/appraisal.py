"""Small conservative fallback for hosts that do not supply semantics."""

import json
import re
from collections.abc import Callable
from pathlib import Path

from .model import Data, Event, Registry

Classifier = Callable[[str], Event | list[Event]]

REACTIONS = {
    "praise": {"gratitude": 1, "happiness": 0.85, "pride": 0.35},
    "thanks": {"gratitude": 1, "satisfaction": 0.6},
    "love": {"affection": 0.9, "gratitude": 0.65},
    "insult": {"hurt": 1, "disappointment": 0.8, "frustration": 0.6},
    "shout": {"caution": 0.85, "concern": 0.55},
    "criticism": {"disappointment": 0.85, "frustration": 0.5},
    "correction": {"regret": 0.65, "curiosity": 0.45},
    "report": {"empathy": 1, "concern": 0.8},
    "apology": {"relief": 1, "trust": 0.45},
    "reassurance": {"calmness": 1, "relief": 0.7},
    "joke": {"amusement": 1, "joy": 0.4},
    "tease": {"amusement": 0.7, "awkwardness": 0.25},
    "sarcasm": {"caution": 0.65, "confusion": 0.5},
    "loss": {"compassion": 1, "sadness": 0.65},
    "distress": {"concern": 1, "empathy": 0.8},
    "success": {"joy": 1, "excitement": 0.85, "admiration": 0.55},
    "failure": {"sympathy": 1, "concern": 0.7},
    "worry": {"empathy": 0.85, "nervousness": 0.45},
    "angry": {"concern": 0.85, "caution": 0.6},
    "betrayal": {"distrust": 0.8, "hurt": 0.55},
    "return": {"nostalgia": 0.7, "happiness": 0.4},
    "question": {"curiosity": 0.65},
    "change": {"calmness": 0.5},
    "neutral": {},
}
NEGATIONS = {
    "no",
    "not",
    "never",
    "isn't",
    "aren't",
    "don't",
    "wasn't",
    "cannot",
    "hardly",
    "nahi",
    "nahin",
    "نہیں",
    "नहीं",
    "मत",
}
PLAY = ("😂", "🤣", "😜", "just kidding", "jk", "mazak", "just teasing")
QUOTES = re.compile(r""""[^"]*"|“[^”]*”|‘[^’]*’|(?<!\w)'[^']*'(?!\w)|`[^`]*`""")


def normalize(text: str) -> str:
    return re.sub(r"([^\W\d_])\1{2,}", r"\1", text.casefold().replace("’", "'"))


class Detector:
    def __init__(self, packs: list[Data] | None = None):
        if packs is not None and (type(packs) is not list or len(packs) > 16):
            raise ValueError("invalid language packs")
        self.rules: dict[str, list[str]] = {}
        for path in sorted(Path(__file__).with_name("packs").glob("*.json")):
            self.add(json.loads(path.read_text(encoding="utf8")))
        for pack in packs or []:
            self.add(pack)

    def add(self, pack: Data) -> None:
        if type(pack) is not dict:
            raise ValueError("invalid language pack")
        for kind, phrases in pack.items():
            if (
                kind not in REACTIONS
                or type(phrases) is not list
                or not 1 <= len(phrases) <= 128
            ):
                raise ValueError("invalid language rule")
            for phrase in phrases:
                if not isinstance(phrase, str) or not 1 <= len(phrase.strip()) <= 100:
                    raise ValueError("invalid phrase")
                self.rules.setdefault(kind, []).append(normalize(phrase))

    def detect(self, text: str) -> list[Event]:
        clean = QUOTES.sub(" ", text)
        s = normalize(clean)
        if re.match(
            r"\s*(?:why (?:does|do|would)|what does|translate|define|explain the phrase|if someone|is it rude|suppose|how do you say)\b",
            s,
        ):
            return [Event("question", "general", confidence=0.65)]
        if re.search(
            r"\b(?:called me|told me|they said|he said|she said|someone said|my friend said)\b",
            s,
        ):
            return [Event("report", "user", confidence=0.75)]
        if any(
            x in s
            for x in ("/s", "🙄", "yeah right", "great, another", "so helpful, now")
        ):
            return [Event("sarcasm", "general", confidence=0.55)]
        loud = clean.isupper() and sum(c.isalpha() for c in clean) >= 5
        energy = 0.68 + 0.1 * loud + 0.04 * min(3, s.count("!"))
        found: dict[str, Event] = {}
        for clause in re.split(r"[,.;!?،۔]|\b(?:but|yet|lekin)\b", s):
            for kind, phrases in self.rules.items():
                for phrase in phrases:
                    pos = clause.find(phrase)
                    if pos < 0:
                        continue
                    end = pos + len(phrase)
                    if (pos and clause[pos - 1].isalnum() and phrase[0].isalnum()) or (
                        phrase[-1].isalnum() and clause[end : end + 1].isalnum()
                    ):
                        continue
                    before = clause[:pos].split()[-3:]
                    after = clause[end:].split()[:1]
                    if NEGATIONS.intersection(before + after):
                        continue
                    target = (
                        "user"
                        if kind
                        in ("loss", "distress", "success", "failure", "worry", "angry")
                        else "assistant"
                    )
                    found[kind] = Event(kind, target, energy, 0.8)
                    break
        if "insult" in found and (
            any(x in s for x in PLAY if x != "jk") or re.search(r"\bjk\b", s)
        ):
            return [Event("tease", confidence=0.45, context="playful")]
        if "apology" in found:
            found.pop("angry", None)
        if "loss" in found or "distress" in found:
            found.pop("joke", None)
        if "reassurance" in found:
            found.pop("worry", None)
        if "loss" in found:
            found.pop("apology", None)
            found.pop("failure", None)
            found.pop("distress", None)
        if loud and not found and not NEGATIONS.intersection(s.split()):
            found["shout"] = Event("shout", confidence=0.4)
        if not found and "?" in s:
            return [Event("question", "general", confidence=0.45)]
        return list(found.values())[:8] or [
            Event("neutral", "general", confidence=0.25)
        ]


def interpret(raw: object, registry: Registry) -> Event:
    if not isinstance(raw, (Event, dict)):
        raise ValueError("expected an event object")
    try:
        event = raw if isinstance(raw, Event) else Event(**raw)
    except TypeError as e:
        raise ValueError("invalid event fields") from e
    if event.kind not in REACTIONS and event.kind not in registry:
        raise ValueError("unknown event")
    if event.context == "quoted" or (
        event.kind in ("insult", "criticism", "shout") and event.target != "assistant"
    ):
        return Event(
            "report" if event.target == "user" else "neutral",
            event.target,
            confidence=event.confidence,
            relevance=event.relevance,
            intensity=event.intensity,
        )
    return event
