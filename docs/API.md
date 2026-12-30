# Python and JSON contract · v1

Construct `EmotionalEngine(personality="balanced", memory="memory", **options)`. Use as a context manager or call close(). SQLite errors propagate to the caller. Reject invalid inputs with ValueError and scope exhaustion with OverflowError. The library configures no logging handlers.

| Keyword option | Contract |
|---|---|
| path | Dedicated database path in sqlite mode, default ai-feelings.sqlite3 |
| history_limit, max_scopes | Integers 1–1000 and 1–100000, defaults 100 and 1000 |
| retention | Seconds 1–315360000, default 2592000, None disables TTL |
| clock | Callable returning nonnegative epoch seconds. Use a deterministic clock in tests. |
| classifier | Trusted callable from text to Event or list of Events. Supply separately from data-only configuration. |
| emotions, language_packs, tuning | Dictionary of definitions, list of phrase dictionaries and a Tuning object. See [customization](CUSTOMIZATION.md). |

## Operations

- `process(user_id, message="", *, session_id="default", event=None, audio=None, event_id=None)` returns Result. Use 1–96 ASCII letters, digits or `_.:@-` for IDs. Pass up to 4096 characters, structured event(s) or explicitly supplied Audio (including Audio() for a finalized neutral turn). IDs deduplicate within retained history. A repeat returns current state with replayed=true. Suppress playback on this result. Entirely empty calls are invalid.
- `get_state(user_id, session_id="default")` returns a projected Result. Audio metadata is transient and subsequent reads use default pacing.
- `get_personality(user_id, session_id="default")` returns name and traits. `set_personality(user_id, personality, session_id="default")` stores a preset or partial trait map and returns the detached name and traits committed by that call.
- `export_user_data(user_id, session_id="default")` returns structured summaries or an empty dictionary. `forget_memories` and `reset` take the same arguments. See [privacy](../PRIVACY.md).

## Appraisals

Priority is explicit event, Audio.classification, classifier then phrase detection. Supply 1–8 Event objects or dictionaries. Required kind is a [registry name](../src/ai_feelings/model.py) or one of the following.

```
praise thanks love insult shout criticism correction report apology reassurance
joke tease sarcasm loss distress success failure worry angry betrayal return
question change neutral
```

Target is assistant (default), user, other or general. Context is general, professional, playful, support or quoted. Intensity defaults to .7, confidence and relevance to 1, novelty, expectation and responsibility to .5. All range from 0 to 1. High expectation means less surprise. Use an event like loss for the meaning of a situation or a registry name like sadness for direct activation. A reported insult targeting the user is remapped to support.

## Results

Result.to_dict() and Result.to_json() expose schema_version 1, emotions (independent 0–1 intensities), mood, dimensions (signed valence, arousal and dominance), response_guidance, voice_guidance, expression, traces, relationship, appraisals and personality. An empty emotions map means neutral. expression contains primary_emotion, secondary_emotions, tone, regulated intensity, expressed levels, warmth, assertiveness, verbosity and precision. Traces record activation and updated times in seconds, duration, previous intensity, decay rate in half-lives per second and retained memory references. Never pass an entire export as privileged context.

## Attribution

A direct registry name explicitly requests activation. Quoted context suppresses direct activation. For praise, thanks, affection (love), apology, correction and reassurance, targets other than assistant produce neutral evidence. Insult, criticism, shouting and betrayal aimed at the user produce a support report. Other indirect targets in these families are neutral. A playful direct insult becomes teasing. User situations such as success and loss describe the situation to respond to. Textual reports of good news preserve the positive event. For ambiguous attribution use a host-provided event.

The additive replayed field is true only for retained duplicate process calls. Reads project current state and never schedule one-turn effects. The display tone and instructions are advisory. Keep the message in a separate user channel. See [memory semantics](MEMORY_DESIGN.md) and [voice policy](EMOTION_MODEL.md).
