"""Small conservative fallback for hosts that do not supply semantics."""

import json
import re
import unicodedata
from collections.abc import Callable
from dataclasses import replace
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
    text = unicodedata.normalize("NFKC", text).casefold().replace("’", "'")
    text = text.translate(str.maketrans({"ي": "ی", "ك": "ک", "ـ": None}))
    return re.sub(r"([^\W\d_])\1{2,}", r"\1", " ".join(text.split()))


USER_EVENTS = {"loss", "distress", "success", "failure", "worry", "angry"}
SOCIAL = {
    "insult",
    "criticism",
    "shout",
    "betrayal",
    "praise",
    "thanks",
    "love",
    "apology",
    "correction",
    "reassurance",
}
META = re.compile(
    r"^(?:why (?:does|do|would)|what does|translate|define|explain the phrase|if someone|is it rude|suppose|how do you say)\b"
)
REPORT = re.compile(
    r"\b(?:called me|told me|(?:he|she|they|someone|(?:my|our|the) [\w-]+) (?:said|says|wrote))\b"
)
PERSON = re.compile(
    r"\b(?:grand)?(?:mother|father|ma|pa|parents?|brother|sister|daughter|son|child|baby|mom|mum|dad|wife|husband|partner|uncle|aunt|friend|cousin|dog|cat|pet|puppy|kitten|loved one)\b"
)
SUPPORT = {"distress", "loss", "worry", "failure", "angry", "report"}
NEGATION_BREAK = {"and", "then", "now", "to", "اور", "और", "aur"}


def word(c: str) -> bool:
    return bool(c) and (
        c.isalnum() or c == "_" or unicodedata.category(c).startswith("M")
    )


def matches(clause: str, phrase: str) -> bool:
    start = 0
    while (pos := clause.find(phrase, start)) >= 0:
        end = pos + len(phrase)
        start = pos + 1
        if (pos and word(clause[pos - 1]) and word(phrase[0])) or (
            word(phrase[-1]) and word(clause[end : end + 1])
        ):
            continue
        left, right = clause[:pos].strip(), clause[end:].strip()
        before = left.rsplit(None, 3)[-3:]
        after = right.split(None, 1)[:1]
        if NEGATIONS.intersection(after):
            continue
        nearest = next(
            (w for w in reversed(before) if w in NEGATIONS or w in NEGATION_BREAK), ""
        )
        if nearest in NEGATIONS:
            continue
        if phrase in ("lost my", "miss my") and not PERSON.search(
            " ".join(right.split()[:3])
        ):
            continue
        if (
            phrase in ("died", "passed away")
            and not PERSON.search(left)
            and not re.search(r"\b(?:he|she|they|someone)\b", left)
        ):
            continue
        if phrase == "i passed" and right.startswith("away"):
            continue
        if phrase == "i lost" and right.startswith("my "):
            continue
        return True
    return False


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
                phrase = normalize(phrase).strip()
                if not phrase:
                    raise ValueError("empty normalized phrase")
                self.rules.setdefault(kind, []).append(phrase)

    def _clause(self, clause: str, energy: float) -> dict[str, Event]:
        if META.match(clause):
            return {"question": Event("question", "general", confidence=0.65)}
        kinds = {
            k
            for k, phrases in self.rules.items()
            if any(matches(clause, p) for p in phrases)
        }
        if REPORT.search(clause):
            if not kinds & USER_EVENTS:
                if kinds & {"insult", "criticism", "betrayal"} or re.search(
                    r"\b(?:stupid|worthless|idiot|wrong|abuse|insulted)\b", clause
                ):
                    return {"report": Event("report", "user", confidence=0.75)}
                return {"neutral": Event("neutral", "general", confidence=0.4)}
            kinds &= USER_EVENTS
        if re.search(r"(?<!\S)/s(?=\s|$)", clause) or any(
            x in clause for x in ("🙄", "yeah right", "great another", "so helpful now")
        ):
            kinds = (kinds & SUPPORT) | {"sarcasm"}
        if "insult" in kinds and (
            any(x in clause for x in PLAY if x != "jk") or re.search(r"\bjk\b", clause)
        ):
            kinds.difference_update({"insult", "joke"})
            kinds.add("tease")
        if "loss" in kinds:
            kinds.difference_update({"failure", "distress", "apology"})
        result = {}
        for k in self.rules:
            if k in kinds:
                result[k] = Event(
                    k, "user" if k in USER_EVENTS else "assistant", energy, 0.8
                )
        if "tease" in kinds:
            result["tease"] = Event("tease", confidence=0.45, context="playful")
        if "sarcasm" in kinds:
            result["sarcasm"] = Event("sarcasm", "general", confidence=0.55)
        return result

    def detect(self, text: str) -> list[Event]:
        def quoted(match: re.Match[str]) -> str:
            # Keep only a harm marker for attribution. A standalone quote stays inert.
            inner = normalize(match[0][1:-1])
            return (
                " abuse "
                if any(matches(inner, p) for p in self.rules["insult"])
                else " "
            )

        clean = QUOTES.sub(quoted, unicodedata.normalize("NFKC", text))
        s = normalize(clean)
        s = re.sub(r", (?=another\b|now\b)", " ", s)
        loud = clean.isupper() and sum(c.isalpha() for c in clean) >= 5
        energy = 0.68 + 0.1 * loud + 0.04 * min(3, s.count("!"))
        found: dict[str, Event] = {}
        for clause in re.split(r"[,.;!?،۔؟।॥；؛]|\b(?:but|yet|lekin|لیکن|लेकिन)\b", s):
            clause = clause.strip()
            if clause:
                found.update(self._clause(clause, energy))
        if "insult" in found and "joke" in found and any(x in s for x in PLAY):
            found.pop("insult")
            found.pop("joke")
            found["tease"] = Event("tease", confidence=0.45, context="playful")
        if "apology" in found:
            found.pop("angry", None)
        if "reassurance" in found:
            found.pop("worry", None)
        if "loss" in found or "distress" in found:
            found.pop("joke", None)
        if loud and not found and not NEGATIONS.intersection(s.split()):
            found["shout"] = Event("shout", confidence=0.4)
        if not found and any(mark in s for mark in "?؟"):
            return [Event("question", "general", confidence=0.45)]
        priority = {"loss": 0, "distress": 1, "correction": 2}
        return sorted(
            found.values(),
            key=lambda e: priority.get(e.kind, 3 if e.kind in SUPPORT else 4),
        )[:8] or [Event("neutral", "general", confidence=0.25)]


def interpret(raw: object, registry: Registry) -> Event:
    if not isinstance(raw, (Event, dict)):
        raise ValueError("expected an event object")
    try:
        event = raw if isinstance(raw, Event) else Event(**raw)
    except TypeError as e:
        raise ValueError("invalid event fields") from e
    if event.kind not in REACTIONS and event.kind not in registry:
        raise ValueError("unknown event")
    if event.context == "quoted":
        return replace(event, kind="report" if event.target == "user" else "neutral")
    if event.kind in SOCIAL and event.target != "assistant":
        harm = event.kind in ("insult", "criticism", "betrayal", "shout")
        return replace(
            event, kind="report" if harm and event.target == "user" else "neutral"
        )
    if event.kind == "insult" and event.context == "playful":
        return replace(event, kind="tease")
    return event
