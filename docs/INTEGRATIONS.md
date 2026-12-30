# Connecting a conversation loop

Read the [official-source compatibility matrix](research/INTEGRATION_FEASIBILITY.md) and [data flow](DATA_FLOW.md). These paths require an authorized host. Local components require no paid services. If you choose a provider, its terms, keys, fees, logging and model availability apply separately.

## Real-time audio first

See [examples/voice.py](../examples/voice.py). Create a VoiceSession per speaker and conversation. Pass a callback that stops synthesis and flushes queued playback. On speech overlap call `session.receive(turn_id, interrupted=True)` immediately. Do not wait for recognition to finish. Partial transcripts return None. Once the host finalizes the utterance, call the following pattern off the audio thread.

```python
from ai_feelings import Audio, render_options

def on_final(session, turn_id, text):
    result = session.receive(turn_id, text, final=True,
        audio=Audio(loudness=.8, pitch_variation=.4, speaking_rate=.6,
                    silence_ms=300, interruptions=0))
    if result is None:
        return None
    return result.response_guidance, render_options(result, "openai_realtime")
```

- Normalize loudness, pitch variation and speaking rate against the speaker's baseline to 0–1. Default .5. Supply counts and milliseconds as nonnegative integers. Use Audio.classification with an Event for a trusted upstream classification. Loudness only adjusts delivery slightly.
- Serialize final turns and assign stable opaque IDs. Drop superseded generation results and duplicate playback at the host. An interruption cancels playback but does not erase a committed turn. Allow latency fallback to the previous style or plain speech. Never block microphone capture on disk I/O.
- Feed only trusted guidance to your host alongside its existing constraints. Keep user text in the user channel. Keep facts, consent, permissions and safety under host control. A new turn after conflict can combine warmth with a cautious mood.
- For a renderer you control, use voice_guidance pitch, speed and amplitude multipliers relative to its normal voice. Apply pause_ms between thoughts and turn_delay_ms after host end-of-turn detection. Yield immediately when interrupted. Respect listening preferences. Laughter and sigh are optional cues. Tuning limits pitch_span, speed_span and volume_span to 0–.3, pause_ms to 50–1000. Sighs are off by default.

| render_options backend | How to use the returned dictionary |
|---|---|
| openai_realtime | Fields for a compatible realtime session. Merge style into existing instructions and speed into audio.output between turns. Preserve policy instructions and other audio settings. |
| openai_speech | Supply speed and instructions to a compatible speech model. Legacy models may reject instructions. |
| google_tts | Merge pitch in semitones, speaking_rate and volume_gain_db into supported AudioConfig settings. |
| text or unknown | Use guidance as a low-priority style hint. Drop unsupported numeric controls and avoid speaking stage directions aloud. |

These are field conversions tested offline. They do not send media or authenticate. For Gemini Live, Grok Voice or another streaming stack, apply compatible instructions only at points supported by the host. If model speech starts automatically, use advice at the next supported turn. Exact timing and laughter are not portable.

## Python or prompt

Run [quickstart](QUICKSTART.md) for Python. For prompt-only use, paste one file from [prompts](../prompts/) as ordinary context or into an authorized instruction field. Prompts cannot run Python, ensure persistence across chats or force a tool call. Consumer UI features may differ by account.

## MCP over local stdio

Install `.[mcp]`. Use the absolute installed ai-feelings-mcp executable in [examples/mcp.json](../examples/mcp.json) if your host supports that configuration shape. Otherwise map command and empty arguments into the host's stdio configuration. Do not install this as an HTTP endpoint. Use an isolated OS process per user/session and restrict tool permissions. Approve export, reset, personality and deletion operations explicitly in the host. Every authorized caller can access that instance's full scope.

Invoke process_interaction with message and optional event_id. Inspect get_emotional_state, get_current_mood, get_response_guidance and get_voice_guidance. Use set_personality with a preset name, export_user_data for summaries, forget_memories for state and history, or reset_emotional_state for full deletion. No tool takes a user ID. Tool selection alone does not guarantee automatic per-message processing.

## REST and JavaScript

Run the following in Bash in an activated environment. Keep the token private. Stop with Ctrl+C.

```sh
export AI_FEELINGS_TOKEN="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
ai-feelings-api
```

The service binds 127.0.0.1 on AI_FEELINGS_PORT (default 8765). Every request requires Authorization with the Bearer scheme and the generated token. No CORS. Use only on a trusted machine. Each token authorizes every operation. Both adapters default to memory. For persistence set AI_FEELINGS_DB to a unique private database path per principal and session. Do not reuse a file between the two processes unless deliberately sharing the same scope.

| Method and path | JSON body or response |
|---|---|
| POST /v1/interactions | Any combination of message, event, audio, event_id per [API](API.md). Returns Result. |
| GET /v1/state | Projected Result |
| GET /v1/mood | mood |
| GET /v1/voice-guidance | Voice fields |
| GET /v1/personality | name and traits |
| PUT /v1/personality | `{"personality":"calm"}` or personality set to a trait object |
| GET /v1/export | Scope summaries |
| DELETE /v1/memory | Forget while keeping personality |
| POST /v1/reset | Clear entire scope |
| GET /v1/health | `{"status":"ok"}` |

Use UTF-8 JSON and at most 32768 bytes. No identity overrides. Expect 400 for invalid data, 401 for failed authorization, 404 for unknown routes, 413 for excessive request size or unsupported transfer encoding and 503 for storage failure.

In a trusted Node 18+ process with the same environment variable set, import the checked-in ESM client. Keep service tokens out of public browser bundles.

```js
import { Feelings } from "./integrations/typescript/client.js";
const api = new Feelings(process.env.AI_FEELINGS_TOKEN);
console.log((await api.process({message: "Thanks!"})).response_guidance);
```
