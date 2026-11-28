import re

from app.agent.templates import TEMPLATES

from .conftest import text_of, understanding

SELLING = re.compile(r"offer|discount|%|₹|book now|don't miss|free", re.I)


def test_refusal_is_short_polite_and_does_not_sell(fake_model, posted, tap, session_state):
    text = text_of(tap(posted("whitening-offer"), "not_interested"))
    assert text == TEMPLATES["not_interested"]
    assert len(re.findall(r"[.!?](?:\s|$)", text)) <= 3
    assert not SELLING.search(text)
    assert fake_model.understand_calls == [] and fake_model.answer_calls == []
    state = session_state()
    assert state["campaign_responses"] == {"whitening-offer": "not_interested"}
    assert state["messages"][-2].content == "Not Interested"


def test_the_reason_is_asked_only_once(posted, tap):
    message = posted()
    tap(message, "not_interested")
    assert text_of(tap(message, "not_interested")) == TEMPLATES["not_interested_again"]
    again = posted()
    assert text_of(tap(again, "not_interested")) == TEMPLATES["not_interested_again"]


def test_typed_refusal(fake_model, posted, send_text, session_state):
    posted("braces-aligners")
    fake_model.understandings = [understanding("not_interested")]
    assert text_of(send_text("not interested")) == TEMPLATES["not_interested"]
    assert session_state()["campaign_responses"] == {"braces-aligners": "not_interested"}


def test_giving_the_reason_gets_thanks(fake_model, posted, tap, send_text):
    tap(posted(), "not_interested")
    fake_model.understandings = [understanding("decline_reason")]
    assert text_of(send_text("Too busy this month")) == TEMPLATES["reason_thanks"]
    assert "asked why they declined: yes." in fake_model.understand_calls[0][0]
    send_text("ok")
    assert "asked why they declined: no." in fake_model.understand_calls[1][0]


def test_a_reason_that_was_not_asked_for_is_a_normal_message(fake_model, send_text):
    fake_model.understandings = [understanding("decline_reason")]
    fake_model.answers = ["How can I help?"]
    assert text_of(send_text("Too busy")) == "How can I help?"


def test_declined_campaign_is_left_out_of_other_answers(fake_model, posted, tap, send_text):
    tap(posted("whitening-offer"), "not_interested")
    fake_model.answers = ["Closed on Mondays."]
    text_of(send_text("When are you open?"))
    system, history = fake_model.answer_calls[0]
    assert "Mode: business" in system
    assert "Teeth Whitening Festive Offer" not in system
    assert "Braces and Aligners Consultation" in system
    assert not any("Festive" in m.content for m in history)


def test_patient_can_raise_it_again(fake_model, posted, tap, send_text):
    tap(posted("whitening-offer"), "not_interested")
    fake_model.understandings = [understanding("campaign_question")]
    fake_model.answers = ["It is valid until 31 January 2027."]
    text_of(send_text("When did that offer end?"))
    system, history = fake_model.answer_calls[0]
    assert "Mode: campaign" in system and "Do not invite or persuade them." in system
    assert any("Festive" in m.content for m in history)


def test_refusal_resets_the_booking(fake_model, posted, tap, send_text, session_state):
    message = posted()
    fake_model.understandings = [understanding("booking", chosen_option="1", name="Asha")]
    send_text("book 1")
    tap(message, "not_interested")
    booking = session_state()["booking"]
    assert booking["stage"] == "none" and booking["name"] == ""


def test_sending_the_campaign_again_clears_the_refusal(posted, tap, session_state):
    tap(posted(), "not_interested")
    posted()
    assert session_state()["campaign_responses"] == {}


def test_changing_the_answer_to_interested(posted, tap, session_state):
    message = posted()
    tap(message, "not_interested")
    assert "Here are the options" in text_of(tap(message, "interested"))
    assert session_state()["campaign_responses"] == {"whitening-offer": "interested"}
