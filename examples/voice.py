"""Serialized host loop with injected response, playback and cancellation callbacks."""

from collections.abc import Callable
from typing import Any

from ai_feelings import Audio, EmotionalEngine, VoiceSession, render_options

Options = dict[str, Any]


class Host:
    def __init__(
        self,
        engine: EmotionalEngine,
        respond: Callable[[str, str], Any],
        render: Callable[[Any, Options], None],
        cancel: Callable[[], None],
        backend: str = "text",
    ):
        self.generation = 0
        self.respond, self.render, self.backend = respond, render, backend

        def interrupt() -> None:
            self.generation += 1
            cancel()

        self.voice = VoiceSession(engine, "speaker", "room", interrupt)

    def receive(
        self,
        uid: str,
        text: str = "",
        *,
        final: bool = False,
        interrupted: bool = False,
        audio: Audio | None = None,
    ) -> Callable[[], bool] | None:
        result = self.voice.receive(
            uid, text, final=final, interrupted=interrupted, audio=audio
        )
        if not result or result.replayed:
            return None
        self.generation += 1
        ticket = self.generation
        # The host keeps policy separate from the utterance and advisory style.
        response = self.respond(text, result.response_guidance)
        controls = render_options(result, self.backend)
        if "guidance" in controls:
            controls = {}

        def deliver() -> bool:
            if ticket != self.generation:
                return False
            self.generation += 1
            self.render(response, controls)
            return True

        return deliver


def main() -> None:
    played = []
    cancelled = []

    def fake_response(message: str, style: str) -> str:
        return "Congratulations!" if "bright" in style else "Thank you."

    with EmotionalEngine() as engine:
        host = Host(
            engine,
            fake_response,
            lambda reply, options: played.append((reply, options)),
            lambda: cancelled.append(True),
            "google_tts",
        )
        host.receive("a", "I")
        first = host.receive("a", "I won", final=True)
        host.receive("b", interrupted=True)
        assert first and not first() and cancelled
        retry = host.receive("a", "I won", final=True)
        assert retry is None
        last = host.receive("b", "Thanks", final=True, audio=Audio(speaking_rate=0.6))
        if last:
            last()
        assert len(played) == 1 and "pitch" in played[0][1]
        print("Simulated delivery", played[0])
        host.backend = "text"
        fallback = host.receive("c", "I got the job!", final=True)
        if fallback:
            fallback()
        assert played[-1] == ("Congratulations!", {})
        print("Text fallback", played[-1][0])


if __name__ == "__main__":
    main()
