from ai_feelings import EmotionalEngine

with EmotionalEngine(personality="friendly") as engine:
    result = engine.process(user_id="user-001", message="You did an amazing job!")
    assert "gratitude" in result.emotions
    assert result.voice_guidance["style"] == "warm"
    assert not engine.get_state("user-002").emotions
    print(result.emotions)
    print(result.mood)
    print(result.response_guidance)
    print(result.voice_guidance)
