import pytest

from app.agent.templates import OPENING_MESSAGE, TEMPLATES

from .conftest import text_of, understanding


def test_the_opening_message_is_the_agreed_text():
    assert OPENING_MESSAGE == "Hello, I would like to make an appointment."


@pytest.mark.parametrize("text", [OPENING_MESSAGE, f"  {OPENING_MESSAGE}  "])
def test_it_gets_a_welcome_without_a_model_call(fake_model, send_text, session_state, text):
    assert text_of(send_text(text)) == TEMPLATES["welcome_booking"]
    assert fake_model.understand_calls == [] and fake_model.answer_calls == []
    booking = session_state().get("booking")
    assert not booking or booking["stage"] == "none"


def test_choosing_a_service_afterwards_asks_for_details(fake_model, send_text):
    send_text(OPENING_MESSAGE)
    fake_model.understandings = [understanding("booking", chosen_option="consultation")]
    text = text_of(send_text("consultation", expects_history=True))
    assert "*Consultation / Smile Analysis Consult*" in text and "your name" in text


def test_an_edited_message_is_read_by_the_model(fake_model, send_text):
    send_text("Hello, I would like to make an appointment for braces.")
    assert len(fake_model.understand_calls) == 1


def test_the_same_words_later_are_read_by_the_model(fake_model, send_text):
    send_text("Hi")
    send_text(OPENING_MESSAGE, expects_history=True)
    assert len(fake_model.understand_calls) == 2


def test_with_a_campaign_the_model_reads_it(fake_model, posted, send_text):
    posted("whitening-offer")
    send_text(OPENING_MESSAGE)
    assert len(fake_model.understand_calls) == 1
