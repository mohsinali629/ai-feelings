"""Transitions. All constants are engineering heuristics."""

from dataclasses import asdict

from .appraisal import REACTIONS
from .model import Data, Event, Registry, bounded

AXES = ("valence", "arousal", "dominance")
NEGATIVE = {"insult", "criticism", "betrayal", "shout"}
POSITIVE = {"praise", "thanks", "love", "reassurance", "success"}
SUPPORT = {"loss", "distress", "failure", "report", "worry", "angry"}


def recover(state: Data, now: float, t: Data) -> float:
    dt = max(0.0, now - state.get("time", now))
    state["time"] = now
    traces = state.setdefault("traces", {})
    total = 0.0
    ids = {h["id"] for h in state.get("history", [])}
    for name, x in list(traces.items()):
        old = x["intensity"]
        x["intensity"] = bounded(old * 2 ** (-dt * x["decay_rate"]))
        x["duration"] = now - x["activation"]
        x["memory_refs"] = [i for i in x["memory_refs"] if i in ids]
        total += old - x["intensity"]
        if x["intensity"] < 0.005:
            del traces[name]
    dims = state.setdefault("dimensions", dict.fromkeys(AXES, 0.0))
    for axis in AXES:
        dims[axis] = round(dims[axis] * 2 ** (-dt * (0.5 + t["resilience"]) / 600), 6)
    rel = state.setdefault(
        "relationship",
        {
            "familiarity": 0.0,
            "warmth": 0.5,
            "trust": 0.5,
            "comfort": 0.5,
            "patience": 0.5,
            "caution": 0.0,
        },
    )
    for k, v in rel.items():
        base = 0 if k in ("familiarity", "caution") else 0.5
        rel[k] = bounded(base + (v - base) * 2 ** (-dt / 86400))
    if state.get("history") and now - state["history"][-1]["time"] >= 1800:
        state["appraisals"] = []
    return round(total, 6)


def transition(
    state: Data,
    events: list[Event],
    now: float,
    t: Data,
    registry: Registry,
    uid: str,
    limit: int,
    recovered: float,
) -> None:
    traces, rel = state["traces"], state["relationship"]
    history = state.setdefault("history", [])
    long = state.setdefault("long_term", {})
    appraisals = []
    for event in events:
        kind = event.kind
        familiar = long.get(kind, {}).get("count", 0)
        strength = event.intensity * event.relevance * event.confidence
        strength *= 0.85 + 0.2 * event.novelty + 0.1 * (1 - event.expectation)
        strength *= 1 + min(3, familiar) * (0.04 if kind in NEGATIVE else -0.025)
        if kind in NEGATIVE:
            strength *= (
                (0.7 + 0.6 * t["sensitivity"])
                * (0.8 + 0.4 * event.responsibility)
                * (1.25 - 0.3 * t["patience"] - 0.2 * rel["trust"])
            )
        elif kind in SUPPORT:
            strength *= 0.75 + 0.5 * t["empathy"]
        elif kind in POSITIVE:
            strength *= 0.8 + 0.4 * t["optimism"]
        elif kind == "question":
            strength *= 0.5 + t["openness"]
        elif kind == "joke":
            strength *= 0.5 + t["humor"]
        strength = bounded(strength)
        appraisals.append(
            {**asdict(event), "prior_count": familiar, "significance": strength}
        )
        if not strength or kind == "neutral":
            continue
        repair = {
            "apology": 0.3 + 0.55 * t["forgiveness"],
            "change": 0.2 + 0.5 * t["adaptability"],
            "reassurance": 0.45,
        }.get(kind, 0.15 if kind in POSITIVE else 0)
        for name, x in traces.items():
            if registry[name].valence < -0.2:
                change = x["intensity"] * repair * strength
                x["intensity"] = bounded(x["intensity"] - change)
                recovered += change
        direction = (
            -1
            if kind in NEGATIVE
            else 1
            if kind in POSITIVE or kind == "apology"
            else 0
        )
        for key, rate in {
            "familiarity": 0.035,
            "warmth": 0.09,
            "trust": 0.07,
            "comfort": 0.08,
            "patience": 0.06,
            "caution": -0.1,
        }.items():
            rel[key] = bounded(
                rel[key] + rate * strength * (1 if key == "familiarity" else direction)
            )
        for name, weight in REACTIONS.get(kind, {kind: 1.0}).items():
            spec = registry[name]
            old = traces.get(name, {})
            value = old.get("intensity", 0.0)
            refs = old.get("memory_refs", [])
            if not refs or refs[-1] != uid:
                refs = [*refs, uid]
            traces[name] = {
                "intensity": bounded(value + (1 - value) * strength * weight),
                "activation": old.get("activation", now),
                "updated": now,
                "duration": old.get("duration", 0),
                "trigger": kind,
                "confidence": event.confidence,
                "decay_rate": (0.5 + t["resilience"]) / spec.half_life,
                "relevance": event.relevance,
                "context": event.context,
                "previous": value,
                "category": spec.category,
                "memory_refs": refs[-min(limit, 4) :],
            }
        long[kind] = {
            "count": min(10000, familiar + 1),
            "time": now,
            "importance": max(strength, long.get(kind, {}).get("importance", 0)),
        }
    state["appraisals"] = appraisals
    evidence = any(a["significance"] and a["kind"] != "neutral" for a in appraisals)
    weight_sum = max(1.0, sum(x["intensity"] for x in traces.values()))
    for axis in AXES if evidence else ():
        target = (
            sum(getattr(registry[k], axis) * x["intensity"] for k, x in traces.items())
            / weight_sum
        )
        dims = state["dimensions"]
        dims[axis] = round(0.65 * dims[axis] + 0.35 * target, 6)
    history.append(
        {
            "id": uid,
            "time": now,
            "kinds": [e.kind for e in events],
            "importance": max(a["significance"] for a in appraisals),
            "relevance": max(e.relevance for e in events),
            "recovery": round(recovered, 6),
            "dimensions": state["dimensions"].copy(),
        }
    )
    del history[:-limit]
    recover(state, now, t)
