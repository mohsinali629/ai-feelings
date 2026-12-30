# Five-minute tutorial

1. Follow [local installation](INSTALLATION.md). Run `ai-feelings-demo`, open the private URL and select a personality.
2. Click Conflict twice. Inspect the intensity bars and the raw JSON under expression.expressed. An assertive, respectful answer can coexist with high internal activation.
3. Click Apology and Good news. Look for residual hurt, relief and joy. Click Forget memory to keep the selected personality, or Reset all to remove it.
4. In Python, give a trusted interpretation when a message is ambiguous.

```python
from ai_feelings import EmotionalEngine, Event

with EmotionalEngine("calm") as engine:
    event = Event("insult", target="user", confidence=0.85)
    turn = engine.process("p1", session_id="room1", event=event)
    assert "empathy" in turn.emotions
    assert "hurt" not in turn.emotions
    print(turn.response_guidance)
    engine.reset("p1", "room1")
```

5. Run `python examples/voice.py` to see interrupt handling and provider fields. Follow the [integration tutorial](INTEGRATIONS.md) to connect an actual host.
