"""Use these callbacks in an owned voice loop. This example never opens a microphone."""

from ai_feelings import Audio, EmotionalEngine, VoiceSession, render_options

with EmotionalEngine() as engine:
    session = VoiceSession(
        engine, "speaker-1", "room-1", cancel=lambda: print("Cancel playback")
    )
    assert session.receive("turn1", "I", interrupted=True) is None
    for index, words in enumerate(
        ["I got the job!", "I'm nervous.", "Just kidding 😂", "My dog died."]
    ):
        result = session.receive(
            f"turn{index + 1}", words, final=True, audio=Audio(speaking_rate=0.6)
        )
        assert result
        print(result.mood, result.voice_guidance)
        print(render_options(result, "openai_realtime"))
