import pytest
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from app.agent.llm import ClaudeModel, ModelError, trim_history
from app.config import Settings, load_settings


class StubChat:
    def __init__(self, response):
        self.response = response

    def invoke(self, messages):
        if isinstance(self.response, Exception):
            raise self.response
        return self.response


def reply(content, stop_reason="end_turn"):
    return AIMessage(content=content, response_metadata={"stop_reason": stop_reason})


def answer_with(response):
    return ClaudeModel(Settings(), chat=StubChat(response)).answer("s", [HumanMessage("hi")])


def test_only_text_blocks_reach_the_patient():
    content = [
        {"type": "thinking", "thinking": "private", "signature": "x"},
        {"type": "text", "text": "Hello"},
    ]
    assert answer_with(reply(content)) == "Hello"


@pytest.mark.parametrize(
    "response",
    [
        reply("partial", stop_reason="max_tokens"),
        reply("no", stop_reason="refusal"),
        reply(""),
        TimeoutError("slow"),
    ],
)
def test_unusable_replies_raise_model_error(response):
    with pytest.raises(ModelError):
        answer_with(response)


def test_error_text_never_repeats_the_cause_message():
    with pytest.raises(ModelError) as caught:
        answer_with(RuntimeError("patient phone 9876543210"))
    assert "9876543210" not in str(caught.value)


def test_missing_key_is_a_model_error():
    with pytest.raises(ModelError, match="ANTHROPIC_API_KEY"):
        ClaudeModel(Settings()).answer("s", [HumanMessage("hi")])


def test_request_sets_effort_and_no_sampling_options():
    model = ClaudeModel(Settings(anthropic_api_key="test-key"))
    assert isinstance(model.chat, ChatAnthropic)
    payload = model.chat._get_request_payload([SystemMessage("s"), HumanMessage("hi")])
    assert payload["model"] == "claude-haiku-5-5"
    assert payload["output_config"] == {"effort": "low"}
    for forbidden in ("temperature", "top_p", "top_k", "thinking"):
        assert forbidden not in payload
    assert payload["messages"][-1]["role"] == "user"


def test_history_starts_with_a_patient_message():
    history = [AIMessage("campaign"), AIMessage("another"), HumanMessage("hi")]
    assert [m.content for m in trim_history(history)] == ["hi"]


def test_wildcard_origin_is_rejected():
    with pytest.raises(ValueError):
        load_settings({"FRONTEND_ORIGINS": "*"})
