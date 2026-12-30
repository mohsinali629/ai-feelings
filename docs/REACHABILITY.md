# Reachability and phrase coverage

All registry names accept explicit events. An empty reaction column means explicit activation only. Neutrality also labels empty results. A reaction weight indicates a possible contribution before regulation, decay and target checks.

| Experience | Category | Contributing event kinds |
|---|---|---|
| admiration | emotion | success |
| affection | emotion | love |
| amusement | emotion | joke, tease |
| anger | emotion |  |
| anxiety | emotion |  |
| awkwardness | emotion | tease |
| calmness | emotion | reassurance, change |
| caution | attitude | shout, sarcasm, angry |
| compassion | experience | loss |
| concern | experience | shout, report, distress, failure, angry |
| conflicting_emotions | experience |  |
| confusion | cognitive | sarcasm |
| contentment | emotion |  |
| curiosity | cognitive | correction, question |
| disappointment | emotion | insult, criticism |
| discouragement | emotion |  |
| disgust | emotion |  |
| distrust | attitude | betrayal |
| embarrassment | emotion |  |
| emotional_neutrality | experience |  |
| empathy | experience | report, distress, worry |
| enthusiasm | emotion |  |
| excitement | emotion | success |
| fear | emotion |  |
| frustration | emotion | insult, criticism |
| gratitude | emotion | praise, thanks, love |
| guilt | emotion |  |
| happiness | emotion | praise, return |
| hope | emotion |  |
| hurt | emotion | insult, betrayal |
| irritation | emotion |  |
| joy | emotion | joke, success |
| nervousness | emotion | worry |
| nostalgia | experience | return |
| pride | emotion | praise |
| regret | emotion | correction |
| relief | emotion | apology, reassurance |
| respect | attitude |  |
| sadness | emotion | loss |
| satisfaction | emotion | thanks |
| shame | emotion |  |
| surprise | emotion |  |
| sympathy | experience | failure |
| trust | attitude | apology |

## Dictionary entries by event

| Event |en | hi | roman-ur | ur |
|---|---:|---:|---:|---:|
| angry | 6 | 2 | 2 | 2 |
| apology | 6 | 4 | 3 | 3 |
| betrayal | 3 | 2 | 2 | 2 |
| change | 3 | 2 | 2 | 2 |
| correction | 14 | 2 | 3 | 2 |
| criticism | 9 | 2 | 2 | 2 |
| distress | 13 | 3 | 4 | 3 |
| failure | 5 | 3 | 3 | 3 |
| insult | 20 | 4 | 6 | 4 |
| joke | 10 | 3 | 3 | 2 |
| loss | 10 | 4 | 3 | 3 |
| love | 7 | 2 | 3 | 2 |
| neutral | 0 | 0 | 0 | 0 |
| praise | 24 | 5 | 9 | 5 |
| question | 0 | 0 | 0 | 0 |
| reassurance | 8 | 2 | 3 | 2 |
| report | 0 | 0 | 0 | 0 |
| return | 3 | 2 | 2 | 2 |
| sarcasm | 0 | 0 | 0 | 0 |
| shout | 3 | 2 | 2 | 2 |
| success | 14 | 3 | 3 | 3 |
| tease | 0 | 0 | 0 | 0 |
| thanks | 7 | 3 | 4 | 2 |
| worry | 8 | 2 | 3 | 2 |
| Total | 173 | 52 | 62 | 48 |

Question, neutral, report, tease and sarcasm use context rules. Counts describe coverage of literal entries only. All added vocabulary is provisional pending native-speaker review.

## Presets and controls

Presets include balanced, friendly, sensitive, calm, professional, cheerful, introverted, extroverted, humorous, confident, caring, serious, patient, playful.

Traits include openness, conscientiousness, extraversion, agreeableness, sensitivity, patience, confidence, humor, empathy, assertiveness, expressiveness, forgiveness, resilience, optimism, formality, adaptability.

Explicit activation can represent states that the dictionary cannot infer reliably.

```python
from ai_feelings import EmotionalEngine, Event

with EmotionalEngine() as engine:
    turn = engine.process("demo", event=[Event("hope"), Event("anxiety")])
    print(turn.emotions)
```

Rebuild with `python docs/reachability.py > docs/REACHABILITY.md` from a checkout installed in editable mode.
