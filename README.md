# AI-Feelings

**Offline emotional simulation for text and voice assistants.** Give an existing conversation loop a consistent style, a memory of recent interactions and practical delivery cues. Your host still understands the message, generates the answer and decides what is safe to do.

Python 3.11+ · Apache-2.0 · No runtime dependencies for the core · No keys or model downloads

AI-Feelings simulates behavior. It has no subjective feelings, consciousness or capacity for suffering.

[Download v0.1.1](https://github.com/mohsinali629/ai-feelings/releases/tag/v0.1.1) for all [26 audit fixes](docs/AUDIT_LEDGER.md). Follow the [installation guide](docs/INSTALLATION.md) to install the wheel offline. See the [activation and language tables](docs/REACHABILITY.md) for the exact scope of the rules.

## Try it locally

From this checkout, in a virtual environment, run the following commands.

```sh
python -m pip install .
python examples/quickstart.py
ai-feelings-demo
```

Open the private local URL printed by the last command. Try **Praise → Conflict → Apology → Good news** and watch residual hurt coexist with joy. The conversation samples are scripted. No text or audio leaves the demo.

![Simulation studio after a four-turn exchange](docs/studio.png)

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

This opts into a local SQLite file. Omit `memory="sqlite"` for an ephemeral session. Use opaque user and session IDs selected by your application. See [privacy controls](PRIVACY.md).

## How it works

```mermaid
flowchart LR
  A[Final turn or host event] --> B[Appraisal]
  B --> C[Named traces and dimensional mood]
  D[Personality] --> C
  C <--> E[Scoped SQLite summaries]
  C --> F[Expression limits]
  F --> G[Text guidance]
  F --> H[Voice cues]
```

- **44 named experiences**, 14 personalities, 16 style controls and configurable recovery.
- **Four phrase packs** for English, Urdu, Roman Urdu and Hindi. Supply structured events or an optional classifier when meaning is ambiguous.
- **Voice turns** with interruption callbacks, replay protection and recommendations for pitch, pace, emphasis, pauses, laughter and more. Connect your own renderer.
- **Integration options** include Python, loopback REST, a typed JavaScript client, optional MCP stdio tools and [prompt templates](prompts/). The [compatibility matrix](docs/research/INTEGRATION_FEASIBILITY.md) distinguishes official API capabilities from consumer products. No automatic execution in a third-party assistant is promised.

## Evidence and limits

[Research notes](docs/research/RESEARCH_CONCLUSION.md) compare appraisal, dimensional, categorical and regulation theories. The model uses engineering heuristics. It cannot reliably infer human emotion from words, pitch or loudness. The [tests](tests/) exercise synthetic scenarios. See [measurements](benchmarks/RESULTS.md), [known limitations](KNOWN_LIMITATIONS.md) and [human evaluation plan](docs/HUMAN_EVALUATION.md).

## Guides

[Installation and offline use](docs/INSTALLATION.md) · [Five-minute tutorial](docs/QUICKSTART.md) · [API](docs/API.md) · [Real-time voice and integrations](docs/INTEGRATIONS.md) · [Personalities and packs](docs/CUSTOMIZATION.md) · [Troubleshooting](docs/TROUBLESHOOTING.md)

[Architecture](docs/ARCHITECTURE.md) · [Model](docs/EMOTION_MODEL.md) · [Memory](docs/MEMORY_DESIGN.md) · [Security](SECURITY.md) · [Developer guide](docs/DEVELOPMENT.md) · [Release checklist](docs/RELEASE.md)

Contributions are welcome under [Apache-2.0](LICENSE). Start with the [contributor guide](CONTRIBUTING.md). Next priorities are independent listener evaluation, device timing checks and community-reviewed language packs. See the [roadmap](ROADMAP.md).
