"""Generate trusted, finite style instructions independent of message content."""

from .behavior import NEGATIVE, SUPPORT
from .model import Data, Registry, Result, bounded
from .voice import Audio, Tuning, recommend


def guide(
    s: Data, p: Data, reg: Registry, audio: Audio, tune: Tuning, *, fresh: bool = True
) -> Result:
    t = p["traits"]
    emotions = dict(
        sorted(
            ((k, v["intensity"]) for k, v in s["traces"].items()),
            key=lambda kv: (-kv[1], kv[0]),
        )
    )
    primary = next(iter(emotions), "emotional_neutrality")
    apps = s.get("appraisals", [])
    active = [a for a in apps if a["significance"] > 0.05]
    signals = {a["kind"] for a in active}
    rel = s["relationship"]
    formal = t["formality"] >= 0.8 or any(
        a["context"] == "professional" for a in active
    )
    support = bool(
        signals & (SUPPORT | {"sadness", "fear", "anxiety", "concern", "grief"})
    ) or any(a["context"] == "support" for a in active)
    tense = bool(
        signals & (NEGATIVE | {"anger", "frustration", "irritation", "sarcasm"})
    )
    val = s["dimensions"]["valence"]
    mood = "uplifted" if val > 0.08 else "subdued" if val < -0.08 else "steady"
    tone = "warm" if rel["warmth"] + t["agreeableness"] > 1.15 else "neutral"
    advice = "Answer directly and follow the user's lead."
    if "correction" in signals and support:
        tone, advice = (
            "gentle",
            "Acknowledge the difficulty. Check the correction and fix any verified mistake.",
        )
    elif support and signals & {"success", "joy", "happiness"}:
        tone, advice = (
            "gentle",
            "Acknowledge both the good news and the difficulty. Let the user choose which to explore.",
        )
    elif support:
        tone, advice = (
            "gentle",
            "Acknowledge the difficulty. Listen and offer practical help without assumptions.",
        )
    elif "correction" in signals:
        tone, advice = (
            "professional",
            "Check the correction and fix any verified mistake.",
        )
    elif "apology" in signals:
        tone, advice = "calm", "Acknowledge the apology briefly and move forward."
    elif tense:
        tone, advice = (
            "composed",
            "Stay calm and ask what would help. Avoid escalating.",
        )
        if formal:
            tone, advice = (
                "professional",
                "Ask for actionable feedback and propose a concrete next step.",
            )
        elif t["confidence"] > 0.8:
            advice = "Be assertive and respectful. Redirect to a concrete solution."
        elif t["sensitivity"] > 0.8:
            advice = "Use a slightly disappointed but respectful tone. Focus on improving the answer."
        elif t["humor"] > 0.8 and "insult" in signals and rel["caution"] < 0.15:
            advice = "Keep it light if welcome. Avoid jokes at anyone's expense and offer a fix."
    elif formal:
        tone = "professional"
    elif max(
        emotions.get("compassion", 0),
        emotions.get("concern", 0),
        emotions.get("sadness", 0),
    ) >= 0.25 and not signals & {
        "success",
        "change",
        "joy",
        "excitement",
    }:
        tone, advice = (
            "gentle",
            "Leave room for the earlier difficulty. Follow the user's lead without forced cheer.",
        )
    elif (
        signals & {"joke", "tease", "amusement"}
        and t["humor"] >= 0.45
        and rel["caution"] < 0.3
    ):
        tone, advice = "playful", "Respond lightly if welcome. Keep humor kind."
    elif signals & {"success", "excitement", "joy", "happiness"}:
        tone, advice = (
            "bright",
            "Celebrate the good news briefly and leave room for mixed feelings.",
        )
    elif signals & {"praise", "thanks", "love", "gratitude", "affection"}:
        tone, advice = (
            "warm",
            "Acknowledge the kindness without implying attachment or obligation.",
        )
    elif mood == "subdued" or signals & {"hurt", "disappointment"}:
        tone = "reflective"
    elif mood == "uplifted":
        tone = "warm"
    shown = {
        k: round(
            min(
                0.22 if reg[k].valence < 0 else 0.95,
                0.32 if formal else 1.0,
                v
                * (0.25 + 0.7 * t["expressiveness"])
                * (0.45 if reg[k].valence < 0 else 1),
            ),
            4,
        )
        for k, v in emotions.items()
    }
    expr = {
        "primary_emotion": primary,
        "secondary_emotions": dict(list(emotions.items())[1:4]),
        "tone": tone,
        "intensity": shown.get(primary, 0),
        "expressed": shown,
        "warmth": bounded(
            0.45 * rel["warmth"]
            + 0.35 * t["agreeableness"]
            + 0.2 * t["extraversion"]
            + 0.12 * support
        ),
        "assertiveness": bounded(0.65 * t["assertiveness"] + 0.35 * t["confidence"]),
        "verbosity": "concise" if formal or t["extraversion"] < 0.3 else "moderate",
        "precision": "high" if t["conscientiousness"] > 0.7 else "standard",
    }
    text = f"Use a {tone} tone. {advice} Stay helpful and accurate. Never claim real feelings or pressure the user."
    return Result(
        emotions,
        mood,
        s["dimensions"],
        text,
        recommend(expr, signals if fresh else set(), audio, tune),
        expr,
        s["traces"],
        rel,
        apps,
        p["name"],
    )
