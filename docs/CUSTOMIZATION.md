# Personality, extensions and language

Choose balanced, friendly, sensitive, calm, professional, cheerful, introverted, extroverted, humorous, confident, caring, serious, patient or playful. Custom dictionaries start at .5 per trait. Use finite numbers from 0 to 1. Supported keys are openness, conscientiousness, extraversion, agreeableness, sensitivity, patience, confidence, humor, empathy, assertiveness, expressiveness, forgiveness, resilience, optimism, formality and adaptability.

```python
import json
from pathlib import Path
from ai_feelings import EmotionalEngine, Tuning


def read(path):
    return json.loads(Path(path).read_text(encoding="utf8"))


with EmotionalEngine(
    personality=read("personalities/custom.json"),
    language_packs=[read("language_packs/example.json")],
    emotions={
        "awe": {
            "valence": 0.6,
            "arousal": 0.65,
            "dominance": -0.1,
            "half_life": 300,
            "category": "experience",
        }
    },
    tuning=Tuning(pitch_span=0.06, speed_span=0.1, laughter=False),
) as engine:
    print(engine.process("demo", "merci").emotions)
    print(engine.process("demo", event={"kind": "awe"}).emotions)
```

Custom names use lowercase ASCII letters and underscores, up to 32 characters. Avoid event names. Use emotion, attitude, cognitive or experience for category. Half-life is 1–604800 seconds. Coordinates range from −1 to 1. Keep definitions consistent for existing scopes.

Packs add literal phrases to existing reaction kinds. All packs are searched together, including English, Roman Urdu, Hindi and Urdu. Include spelling variants and community review. Test negation before and after the phrase, mixed scripts, informal uses, quoted speech and emoji. Phrase matching cannot resolve every intent. Use structured context for sensitive cases. Only load reviewed local JSON configuration. A Python classifier runs with full process permissions.

## Language scope

The [generated pack counts](REACHABILITY.md) cover 19 literal categories per pack. Added Urdu, Hindi and Roman Urdu phrases are provisional. No native-speaker validation is claimed. Matching uses Unicode NFKC, case folding, whitespace normalization, selected Arabic letter normalization and boundaries that include combining marks. A short negation window, known quoted spans, reported speech, sarcasm markers and clause-level ranking help with common cases. Creative spellings, complex syntax, kinship descriptions and ambiguous losses still need a trusted host interpretation.
