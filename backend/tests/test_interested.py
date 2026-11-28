from datetime import timedelta

import pytest

from app.agent.llm import ModelError
from app.agent.templates import PRICE_LABEL, TEMPLATES
from app.agent.tools import lookup_campaign
from app.data.repository import load_data

from .conftest import NOW, text_of, understanding

PERSONAL_WORDS = ("your name", "phone number", "preferred day")


def test_tapping_interested_names_the_campaign_and_lists_options(fake_model, posted, tap, session_state):
    text = text_of(tap(posted("whitening-offer")))
    assert "*Teeth Whitening Festive Offer*" in text
    assert "1. In-office whitening\n2. Take-home whitening kit" in text
    assert not any(word in text for word in PERSONAL_WORDS)
    assert fake_model.understand_calls == [] and fake_model.answer_calls == []
    state = session_state()
    assert state["campaign_responses"] == {"whitening-offer": "interested"}
    assert state["messages"][-2].content == "I'm Interested"


def test_typed_interest_is_treated_like_the_button(fake_model, posted, send_text, session_state):
    posted("braces-aligners")
    fake_model.understandings = [understanding("interested")]
    text = text_of(send_text("I'm interested"))
    assert "1. Braces consultation" in text
    assert session_state()["campaign_responses"] == {"braces-aligners": "interested"}
    assert fake_model.answer_calls == []


def test_typed_interest_without_a_campaign_is_an_ordinary_question(fake_model, send_text):
    fake_model.understandings = [understanding("interested")]
    fake_model.answers = ["What would you like to know?"]
    assert text_of(send_text("I'm interested")) == "What would you like to know?"


def test_ended_campaign(clock, posted, tap):
    message = posted("whitening-offer")
    clock["now"] = NOW + timedelta(days=90)
    assert text_of(tap(message)) == TEMPLATES["campaign_ended"].format(campaign="Teeth Whitening Festive Offer")


def test_campaign_question_uses_the_newest_campaign(fake_model, posted, send_text):
    posted("braces-aligners")
    posted("whitening-offer")
    fake_model.understandings = [understanding("campaign_question")]
    fake_model.answers = ["It is valid until 31 January 2027."]
    assert text_of(send_text("How long is it valid?")) == "It is valid until 31 January 2027."
    system = fake_model.answer_calls[0][0]
    assert "Mode: campaign" in system
    assert "<campaign>{" in system and '"has_ended": false' in system
    assert "31 January 2027" in system and "2027-01-31" not in system
    assert "invite them to choose an option" in system
    assert "no-cost EMI" not in system


def test_campaign_figures_are_quoted_with_the_note(fake_model, posted, send_text):
    posted("whitening-offer")
    fake_model.understandings = [understanding("campaign_question")]
    fake_model.answers = ["In-office whitening is ₹9,000."]
    assert text_of(send_text("Price?")) == f"In-office whitening is ₹9,000.\n{PRICE_LABEL}"


def test_another_campaigns_figures_are_blocked(fake_model, posted, send_text):
    posted("whitening-offer")
    fake_model.understandings = [understanding("campaign_question")]
    fake_model.answers = ["EMI starts at ₹30,000."]
    assert text_of(send_text("EMI?")) == TEMPLATES["not_sure"]


def test_general_question_stays_in_business_mode(fake_model, posted, send_text, session_state):
    posted("whitening-offer")
    fake_model.answers = ["We are in Madhapur, Hyderabad."]
    text_of(send_text("Where are you?"))
    system = fake_model.answer_calls[0][0]
    assert "Mode: business" in system and "<campaign>{" not in system
    assert session_state()["active_campaign_id"] == "whitening-offer"


def test_campaign_question_before_any_campaign_lists_offers(fake_model, send_text):
    fake_model.understandings = [understanding("campaign_question")]
    text_of(send_text("Any offers?"))
    system = fake_model.answer_calls[0][0]
    assert "Mode: business" in system and "Braces and Aligners Consultation" in system


def test_understand_prompt_describes_the_campaign(fake_model, posted, send_text):
    posted("whitening-offer")
    send_text("hello")
    system = fake_model.understand_calls[0][0]
    assert "Active campaign: Teeth Whitening Festive Offer." in system
    assert "In-office whitening, Take-home whitening kit" in system


def test_understand_prompt_lists_the_coming_days(fake_model, send_text):
    send_text("Saturday please")
    system = fake_model.understand_calls[0][0]
    assert "Today is Saturday, 2026-11-28" in system
    assert "Sunday 2026-11-29, Monday 2026-11-30" in system
    assert "Saturday 2026-12-05." in system
    assert "A weekday name means the first such day in that list" in system


def test_campaign_mode_leaves_out_other_campaigns(fake_model, posted, tap, send_text):
    tap(posted("whitening-offer"))
    posted("braces-aligners")
    fake_model.understandings = [understanding("campaign_question")]
    send_text("Which offer were we discussing?")
    history = [m.content for m in fake_model.answer_calls[0][1]]
    assert not any("Whitening" in content for content in history)
    assert any("Braces and Aligners Consultation" in content for content in history)
    assert history[-1] == "Which offer were we discussing?"


def test_model_failure_on_a_campaign_question(fake_model, posted, send_text):
    posted()
    fake_model.understandings = [understanding("campaign_question")]
    fake_model.answers = [ModelError("boom")]
    assert text_of(send_text("Price?")) == TEMPLATES["fallback"]


@pytest.mark.parametrize("action", ["interested", "not_interested"])
def test_buttons_on_older_campaign_messages_are_refused(posted, tap, action):
    old = posted("whitening-offer")
    posted("braces-aligners")
    response = tap(old, action)
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "stale_button"


def test_button_for_an_unknown_campaign(posted, tap):
    message = posted()
    message["campaign"]["id"] = "nope"
    response = tap(message)
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "unknown_campaign"


def test_campaign_details_are_written_for_patients():
    data = load_data()
    today = NOW.date()
    camp, whitening, braces = (lookup_campaign(c["id"], data, today) for c in data.campaigns)
    assert camp["event_date"] == "Sunday, 17 January 2027"
    assert camp["options"][0] == {"label": "11 AM to 1 PM"}
    assert whitening["valid_until"] == "31 January 2027" and whitening["discount"] == "25%"
    assert whitening["options"][0] == {
        "label": "In-office whitening",
        "price": "₹9,000",
        "regular_price": "₹12,000",
    }
    assert braces["emi"]["minimum_plan"] == "₹30,000"
    # The stored data is not changed.
    assert data.campaign("braces-aligners")["emi"]["minimum_plan"] == 30000
