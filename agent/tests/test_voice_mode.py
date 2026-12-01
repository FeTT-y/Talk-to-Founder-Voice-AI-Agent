import pytest

import agent
from agent import Assistant, get_voice_mode


def test_default_mode_is_realtime(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("VOICE_MODE", raising=False)
    assert get_voice_mode() == "realtime"


@pytest.mark.parametrize(
    ("value", "expected"),
    [("cascade", "cascade"), ("CASCADE ", "cascade"), ("realtime", "realtime"), ("realtime_lk", "realtime_lk"), ("nonsense", "realtime")],
)
def test_voice_mode_parsing(
    monkeypatch: pytest.MonkeyPatch, value: str, expected: str
) -> None:
    monkeypatch.setenv("VOICE_MODE", value)
    assert get_voice_mode() == expected


def test_realtime_assistant_does_not_pin_a_text_llm() -> None:
    # An agent-level llm would override the session's realtime model.
    from livekit.agents import NOT_GIVEN

    realtime_agent = Assistant(use_session_llm=True)
    cascade_agent = Assistant()
    assert realtime_agent.llm in (None, NOT_GIVEN)
    assert cascade_agent.llm is not None and cascade_agent.llm is not NOT_GIVEN


def test_module_exposes_build_session() -> None:
    assert callable(agent.build_session)
