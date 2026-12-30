"""Regenerate the reachability report from the installed engine."""

import json
from pathlib import Path

import ai_feelings
from ai_feelings import Registry
from ai_feelings.appraisal import REACTIONS
from ai_feelings.personality import PRESETS, TRAITS

print("# Reachability and phrase coverage\n")
print(
    "All registry names accept explicit events. An empty reaction column means explicit activation only. Neutrality also labels empty results. A reaction weight indicates a possible contribution before regulation, decay and target checks.\n"
)
print("| Experience | Category | Contributing event kinds |\n|---|---|---|")
for name, spec in sorted(Registry().items()):
    triggers = [k for k, weights in REACTIONS.items() if name in weights]
    print(f"| {name} | {spec.category} | {', '.join(triggers)} |")
print("\n## Dictionary entries by event\n")
packs = {
    p.stem: json.loads(p.read_text(encoding="utf8"))
    for p in sorted(Path(ai_feelings.__file__).with_name("packs").glob("*.json"))
}
print("| Event |" + " | ".join(packs) + " |")
print("|---|" + "---:|" * len(packs))
for kind in [*sorted(REACTIONS), "Total"]:
    counts = [
        sum(map(len, p.values())) if kind == "Total" else len(p.get(kind, []))
        for p in packs.values()
    ]
    print("|", kind, "|", " | ".join(map(str, counts)), "|")
print(
    "\nQuestion, neutral, report, tease and sarcasm use context rules. Counts describe coverage of literal entries only. All added vocabulary is provisional pending native-speaker review."
)
print("\n## Presets and controls\n")
print("Presets include " + ", ".join(PRESETS) + ".\n")
print("Traits include " + ", ".join(TRAITS) + ".\n")
print("""Explicit activation can represent states that the dictionary cannot infer reliably.

```python
from ai_feelings import EmotionalEngine, Event

with EmotionalEngine() as engine:
    turn = engine.process("demo", event=[Event("hope"), Event("anxiety")])
    print(turn.emotions)
```

Rebuild with `python docs/reachability.py > docs/REACHABILITY.md` from a checkout installed in editable mode.""")
