import logging

import pytest

from app.agent.llm import ModelError
from app.agent.templates import TEMPLATES

from .conftest import SESSION_ID, understanding

OTHER_SESSION = "5d1a2b3c-4e5f-4a1b-8c2d-9e0f1a2b3c4d"


def only_reply(response):
    assert response.status_code == 200, response.text
    body = response.json()
    assert len(body["replies"]) == 1
    message = body["replies"][0]
    assert message["sender"] == "clinic" and message["type"] == "text"
    assert message["id"] and message["created_at"] and message["campaign"] is None
    return body, message["text"]


def test_health(client):
    assert client.get("/health").json() == {"status": "ok", "model_configured": False}


def test_business_question_is_answered_from_clinic_data(fake_model, send_text):
    fake_model.answers = ["On Sundays we are open from 11:00 AM to 5:00 PM."]
    body, text = only_reply(send_text("What are your Sunday timings?"))
    assert text == "On Sundays we are open from 11:00 AM to 5:00 PM."
    assert body["fallback"] is False and body["active_campaign_id"] is None
    system = fake_model.answer_calls[0][0]
    for fact in ("Dr. A. Manasa", "Madhapur", "11:00 AM to 5:00 PM", "Teeth Whitening Festive Offer"):
        assert fact in system
    assert "Mode: business" in system


def test_consultation_answer_to_a_price_question_is_sent_as_is(fake_model, send_text):
    answer = "Costs are explained after a consultation. Call +91 73861 02171 to book."
    fake_model.answers = [answer]
    _, text = only_reply(send_text("How much is a root canal?"))
    assert text == answer
    system = fake_model.answer_calls[0][0]
    assert "Treatment prices are not published" in system
    assert "₹" not in system


@pytest.mark.parametrize("invented", ["It is only ₹999.", "Whitening is ₹9,000."])
def test_a_quoted_price_is_blocked_outside_a_campaign(fake_model, send_text, invented):
    fake_model.answers = [invented]
    _, text = only_reply(send_text("How much is it?"))
    assert text == TEMPLATES["not_sure"]


def test_later_questions_see_earlier_messages(fake_model, send_text):
    fake_model.answers = ["Yes, in a single visit.", "About one hour."]
    send_text("Do you do single sitting root canals?")
    send_text("How long does it take?", expects_history=True)
    history = [m.content for m in fake_model.answer_calls[1][1]]
    assert history == [
        "Do you do single sitting root canals?",
        "Yes, in a single visit.",
        "How long does it take?",
    ]


def test_sessions_do_not_share_history(fake_model, send_text):
    send_text("My name is Asha")
    send_text("What is my name?", session_id=OTHER_SESSION)
    assert [m.content for m in fake_model.answer_calls[1][1]] == ["What is my name?"]


@pytest.mark.parametrize("intent", ["emergency", "medical_advice", "off_topic", "non_english"])
def test_fixed_replies_do_not_use_the_answer_model(fake_model, send_text, intent):
    fake_model.understandings = [understanding(intent)]
    _, text = only_reply(send_text("..."))
    assert text == TEMPLATES[intent]
    assert fake_model.answer_calls == []


@pytest.mark.parametrize("failing", ["understandings", "answers"])
def test_model_failure_gives_the_fallback(fake_model, send_text, failing):
    setattr(fake_model, failing, [ModelError("boom")])
    body, text = only_reply(send_text("Hello"))
    assert text == TEMPLATES["fallback"]
    assert body["fallback"] is True


def test_fallback_does_not_stick_to_the_next_turn(fake_model, send_text):
    fake_model.answers = [ModelError("boom"), "Hello again."]
    send_text("Hello")
    body, text = only_reply(send_text("Hello?", expects_history=True))
    assert (text, body["fallback"]) == ("Hello again.", False)


def test_message_of_1000_characters_is_accepted(send_text):
    assert send_text("a" * 1000).status_code == 200


def test_message_over_1000_characters_is_refused(fake_model, send_text):
    response = send_text("a" * 1001)
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "message_too_long"
    assert fake_model.understand_calls == []


@pytest.mark.parametrize(
    "body",
    [
        {"session_id": SESSION_ID, "expects_history": False, "type": "text", "text": "   "},
        {"session_id": "not-a-uuid", "expects_history": False, "type": "text", "text": "hi"},
        {"session_id": SESSION_ID, "type": "text", "text": "hi"},
    ],
)
def test_invalid_requests(client, body):
    response = client.post("/chat", json=body)
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "invalid_request"


def test_unexpected_errors_hide_details(fake_model, send_text):
    fake_model.answers = [RuntimeError("secret detail")]
    response = send_text("Hello")
    assert response.status_code == 500
    assert response.json()["error"]["code"] == "server_error"
    assert "secret detail" not in response.text


def test_only_configured_origins_are_allowed(client):
    headers = {"Origin": "http://localhost:5173"}
    assert client.get("/health", headers=headers).headers["access-control-allow-origin"] == headers["Origin"]
    other = client.get("/health", headers={"Origin": "https://evil.example"})
    assert "access-control-allow-origin" not in other.headers


def test_request_log_has_only_method_route_status_and_time(client, send_text, caplog):
    caplog.set_level(logging.DEBUG)
    send_text("PRIVATE words 9876543210")
    client.post("/campaigns/checkup-camp/send?note=PRIVATE", json={"session_id": SESSION_ID, "expects_history": True})
    lines = [r.getMessage() for r in caplog.records if r.name == "app.requests"]
    assert len(lines) == 2
    assert lines[0].startswith("POST /chat 200 ") and lines[0].endswith("ms")
    assert lines[1].startswith("POST /campaigns/{campaign_id}/send 200 ")
    for secret in ("PRIVATE", "9876543210", SESSION_ID):
        assert not any(secret in line for line in lines)


def test_debug_settings_cannot_print_request_bodies(client):
    for name in ("anthropic", "httpx", "httpcore"):
        assert logging.getLogger(name).getEffectiveLevel() >= logging.WARNING
