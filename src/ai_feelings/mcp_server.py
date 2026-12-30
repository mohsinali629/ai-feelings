"""One local stdio subprocess per authorized session."""

import os
from typing import Any

from .engine import EmotionalEngine
from .model import Data


def build(engine: EmotionalEngine) -> Any:
    from mcp.server.fastmcp import FastMCP

    server = FastMCP("ai-feelings")
    user = "local"

    @server.tool()
    def process_interaction(message: str, event_id: str | None = None) -> Data:
        """Process a final turn. Output is simulated advisory style."""
        return engine.process(user, message, event_id=event_id).to_dict()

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
        engine.set_personality(user, personality)
        return engine.get_personality(user)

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
    path = os.getenv("AI_FEELINGS_DB")
    with (
        EmotionalEngine(memory="sqlite", path=path)
        if path
        else EmotionalEngine() as engine
    ):
        build(engine).run(transport="stdio")


if __name__ == "__main__":
    main()
