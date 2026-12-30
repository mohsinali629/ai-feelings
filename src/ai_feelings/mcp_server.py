"""One local stdio subprocess per authorized session."""

from typing import Any

from .adapters import OWNER, interact, local_engine
from .engine import EmotionalEngine
from .model import Data


def build(engine: EmotionalEngine) -> Any:
    from mcp.server.fastmcp import FastMCP

    server = FastMCP("ai-feelings")
    user = OWNER

    @server.tool()
    def process_interaction(
        message: str = "",
        event_id: str | None = None,
        event: Data | list[Data] | None = None,
        audio: Data | None = None,
    ) -> Data:
        """Process a final turn. Output is simulated advisory style."""
        data: Data = {"message": message, "event_id": event_id, "event": event}
        if audio is not None:
            data["audio"] = audio
        return interact(engine, data)

    @server.tool()
    def get_emotional_state() -> Data:
        return engine.get_state(user).to_dict()

    @server.tool()
    def get_current_mood() -> str:
        return engine.get_state(user).mood

    @server.tool()
    def get_response_guidance() -> str:
        return engine.get_state(user).response_guidance

    @server.tool()
    def get_voice_guidance() -> Data:
        return engine.get_state(user).voice_guidance

    @server.tool()
    def set_personality(personality: str) -> Data:
        return engine.set_personality(user, personality)

    @server.tool()
    def reset_emotional_state() -> str:
        engine.reset(user)
        return "Reset including personality"

    @server.tool()
    def forget_memories() -> str:
        engine.forget_memories(user)
        return "Cleared history and affect"

    @server.tool()
    def export_user_data() -> Data:
        return engine.export_user_data(user)

    return server


def main() -> None:
    with local_engine() as engine:
        build(engine).run(transport="stdio")


if __name__ == "__main__":
    main()
