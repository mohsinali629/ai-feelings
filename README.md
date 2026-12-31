# AI-Feelings

[![PyPI version](https://img.shields.io/pypi/v/ai-feelings.svg)](https://pypi.org/project/ai-feelings/)

**Offline emotional simulation for text and voice assistants.** Give an existing conversation loop a consistent style, a memory of recent interactions and practical delivery cues. Your host still understands the message, generates the answer and decides what is safe to do.

Python 3.11+ · Apache-2.0 · No runtime dependencies for the core · No keys or model downloads

AI-Feelings simulates behavior. It has no subjective feelings, consciousness or capacity for suffering.

## Install

Install [AI-Feelings from PyPI](https://pypi.org/project/ai-feelings/) in a virtual environment with Python 3.11 or newer.

```sh
python -m pip install ai-feelings==0.1.2
ai-feelings-demo
```

For MCP support, install `"ai-feelings[mcp]==0.1.2"`. See the [installation guide](https://github.com/mohsinali629/ai-feelings/blob/v0.1.2/docs/INSTALLATION.md) to install the wheel offline. See the [activation and language tables](https://github.com/mohsinali629/ai-feelings/blob/v0.1.2/docs/REACHABILITY.md) for the exact scope of the rules.

## Run from source

From this checkout, in a virtual environment, run the following commands.

```sh
python -m pip install .
python examples/quickstart.py
ai-feelings-demo
```

Open the private local URL printed by the last command. Try **Praise → Conflict → Apology → Good news** and watch residual hurt coexist with joy. The conversation samples are scripted. No text or audio leaves the demo.

![Simulation studio after a four-turn exchange](https://raw.githubusercontent.com/mohsinali629/ai-feelings/v0.1.2/docs/studio.png)

## Use the engine

```python
from ai_feelings import EmotionalEngine

with EmotionalEngine(personality="friendly", memory="sqlite") as engine:
    result = engine.process(user_id="user-001", message="You did an amazing job!")
    print(result.emotions)
    print(result.mood)
    print(result.response_guidance)
    print(result.voice_guidance)
```

This opts into a local SQLite file. Omit `memory="sqlite"` for an ephemeral session. Use opaque user and session IDs selected by your application. See [privacy controls](https://github.com/mohsinali629/ai-feelings/blob/v0.1.2/PRIVACY.md).

## How it works

The engine uses appraisal rules to update emotion and mood, applies personality and expression limits, then returns text guidance and voice cues. Optional SQLite storage keeps summaries separate by user and session.

- **44 named experiences**, 14 personalities, 16 style controls and configurable recovery.
- **Four phrase packs** for English, Urdu, Roman Urdu and Hindi. Supply structured events or an optional classifier when meaning is ambiguous.
- **Voice turns** with interruption callbacks, replay protection and recommendations for pitch, pace, emphasis, pauses, laughter and more. Connect your own renderer.
- **Integration options** include Python, loopback REST, a typed JavaScript client, optional MCP stdio tools and [prompt templates](https://github.com/mohsinali629/ai-feelings/tree/v0.1.2/prompts/). The [compatibility matrix](https://github.com/mohsinali629/ai-feelings/blob/v0.1.2/docs/research/INTEGRATION_FEASIBILITY.md) distinguishes official API capabilities from consumer products. No automatic execution in a third-party assistant is promised.

## Evidence and limits

[Research notes](https://github.com/mohsinali629/ai-feelings/blob/v0.1.2/docs/research/RESEARCH_CONCLUSION.md) compare appraisal, dimensional, categorical and regulation theories. The model uses engineering heuristics. It cannot reliably infer human emotion from words, pitch or loudness. The [tests](https://github.com/mohsinali629/ai-feelings/tree/v0.1.2/tests/) exercise synthetic scenarios. See [measurements](https://github.com/mohsinali629/ai-feelings/blob/v0.1.2/benchmarks/RESULTS.md), [known limitations](https://github.com/mohsinali629/ai-feelings/blob/v0.1.2/KNOWN_LIMITATIONS.md) and [human evaluation plan](https://github.com/mohsinali629/ai-feelings/blob/v0.1.2/docs/HUMAN_EVALUATION.md).

## Guides

[Installation and offline use](https://github.com/mohsinali629/ai-feelings/blob/v0.1.2/docs/INSTALLATION.md) · [Five-minute tutorial](https://github.com/mohsinali629/ai-feelings/blob/v0.1.2/docs/QUICKSTART.md) · [API](https://github.com/mohsinali629/ai-feelings/blob/v0.1.2/docs/API.md) · [Real-time voice and integrations](https://github.com/mohsinali629/ai-feelings/blob/v0.1.2/docs/INTEGRATIONS.md) · [Personalities and packs](https://github.com/mohsinali629/ai-feelings/blob/v0.1.2/docs/CUSTOMIZATION.md) · [Troubleshooting](https://github.com/mohsinali629/ai-feelings/blob/v0.1.2/docs/TROUBLESHOOTING.md)

[Architecture](https://github.com/mohsinali629/ai-feelings/blob/v0.1.2/docs/ARCHITECTURE.md) · [Model](https://github.com/mohsinali629/ai-feelings/blob/v0.1.2/docs/EMOTION_MODEL.md) · [Memory](https://github.com/mohsinali629/ai-feelings/blob/v0.1.2/docs/MEMORY_DESIGN.md) · [Security](https://github.com/mohsinali629/ai-feelings/blob/v0.1.2/SECURITY.md) · [Developer guide](https://github.com/mohsinali629/ai-feelings/blob/v0.1.2/docs/DEVELOPMENT.md) · [Release checklist](https://github.com/mohsinali629/ai-feelings/blob/v0.1.2/docs/RELEASE.md)

Contributions are welcome under [Apache-2.0](https://github.com/mohsinali629/ai-feelings/blob/v0.1.2/LICENSE). Start with the [contributor guide](https://github.com/mohsinali629/ai-feelings/blob/v0.1.2/CONTRIBUTING.md). Next priorities are independent listener evaluation, device timing checks and community-reviewed language packs. See the [roadmap](https://github.com/mohsinali629/ai-feelings/blob/v0.1.2/ROADMAP.md).
