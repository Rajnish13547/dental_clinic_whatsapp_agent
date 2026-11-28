import logging
from datetime import timedelta

import pytest

from app.agent.llm import ModelError
from app.agent.templates import TEMPLATES
from app.agent.tools import check_clinic_hours, resolve_option
from app.data.repository import load_data

from .conftest import NOW, text_of, understanding

DETAILS = {"name": "Asha", "phone": "98765 43210", "preferred_date": "2026-12-05", "preferred_time": "11:00"}


@pytest.fixture
def book(fake_model, send_text):
    """Sends one message that the model understands as a booking step."""

    def send(text: str = "...", **fields) -> str:
        fake_model.understandings.append(understanding("booking", **fields))
        return text_of(send_text(text))

    return send


def test_choosing_an_option_asks_for_details(posted, tap, book, session_state):
    tap(posted("whitening-offer"))
    text = book("In office please", chosen_option="In-office whitening")
    assert "*In-office whitening*" in text
    assert "your name, your phone number and your preferred day and time" in text
    assert "medical" not in text.lower() and "payment" not in text.lower()
    assert session_state()["booking"]["stage"] == "collecting"


@pytest.mark.parametrize("fields", [{}, {"name": "Asha"}, {"chosen_option": "whitening"}])
def test_no_details_are_asked_before_an_option_is_chosen(posted, book, fields):
    posted("whitening-offer")
    text = book(**fields)
    assert text == TEMPLATES["ask_option"].format(options="1. In-office whitening\n2. Take-home whitening kit")


def test_service_booking_without_a_campaign(book):
    assert book() == TEMPLATES["ask_service"]
    assert "*Root Canal Treatment (RCT)*" in book(chosen_option="root canal")


def test_full_details_give_an_unconfirmed_summary(posted, book, session_state):
    posted("whitening-offer")
    book(chosen_option="1")
    text = book(**DETAILS)
    for part in ("In-office whitening", "Asha", "9876543210", "Saturday, 5 December 2026, 11:00 AM"):
        assert part in text
    assert "*not confirmed*" in text and "has not been sent to the clinic" in text
    assert "+91 73861 02171" in text
    assert session_state()["booking"]["stage"] == "summarised"


def test_details_arrive_in_pieces(posted, book):
    posted("whitening-offer")
    book(chosen_option="take home")
    text = book(name="Asha")
    assert text.startswith("Thank you.")
    assert "your phone number and your preferred day and time" in text and "your name" not in text
    text = book(phone="+91 9876543210", preferred_date="2026-12-05")
    assert "your preferred time" in text
    assert "*not confirmed*" in book(preferred_time="15:30")


def test_a_change_after_the_summary(posted, book):
    posted("whitening-offer")
    book(chosen_option="1", **DETAILS)
    assert "6 December 2026, 12:00 PM" in book(preferred_date="2026-12-06", preferred_time="12:00")


@pytest.mark.parametrize(
    "date, time, reason",
    [
        ("2026-11-30", "11:00", "we are closed on Mondays"),
        ("2026-11-27", "11:00", "that date has passed"),
        ("2026-11-28", "09:30", "that time has passed"),
        ("2026-12-05", "20:00", "we are open 9:00 AM to 8:00 PM that day"),
        ("2026-12-06", "10:00", "we are open 11:00 AM to 5:00 PM that day"),
    ],
)
def test_closed_times_are_refused(posted, book, session_state, date, time, reason):
    posted("whitening-offer")
    book(chosen_option="1")
    text = book(name="Asha", phone="9876543210", preferred_date=date, preferred_time=time)
    assert text == TEMPLATES["closed_time"].format(reason=reason)
    assert session_state()["booking"]["stage"] == "collecting"
    assert "*not confirmed*" in book(preferred_date="2026-12-05", preferred_time="11:00")


@pytest.mark.parametrize("phone", ["12345", "5876543210", "98765432100", "call me"])
def test_incomplete_phone_numbers(posted, book, session_state, phone):
    posted("whitening-offer")
    book(chosen_option="1")
    assert book(phone=phone) == TEMPLATES["invalid_phone"]
    assert session_state()["booking"]["phone"] == ""


def test_overlong_name_is_asked_again(posted, book):
    posted("whitening-offer")
    book(chosen_option="1")
    assert "your name" in book(name="A" * 61)


def test_declining_clears_details(posted, book, session_state):
    posted("whitening-offer")
    book(chosen_option="1", name="Asha", phone="9876543210")
    assert book(declines_details=True) == TEMPLATES["declined_details"]
    booking = session_state()["booking"]
    assert booking["stage"] == "declined"
    assert booking["name"] == booking["phone"] == ""


def test_camp_asks_only_name_and_phone(posted, book):
    posted("checkup-camp")
    text = book(chosen_option="1 PM to 3 PM")
    assert "your name and your phone number" in text and "preferred" not in text
    summary = book(name="Asha", phone="9876543210")
    assert "Free Dental Check-up Camp, 1 PM to 3 PM" in summary
    assert "Sunday, 17 January 2027, 1 PM to 3 PM" in summary


def test_camp_after_it_ended(clock, posted, book):
    posted("checkup-camp")
    clock["now"] = NOW + timedelta(days=90)
    assert book(chosen_option="1") == TEMPLATES["campaign_ended"].format(campaign="Free Dental Check-up Camp")


def test_new_campaign_resets_the_booking(posted, book, session_state):
    posted("whitening-offer")
    book(chosen_option="1", name="Asha")
    posted("braces-aligners")
    booking = session_state()["booking"]
    assert booking["stage"] == "none" and booking["name"] == booking["option"] == ""


def test_details_labelled_as_something_else_still_reach_the_booking(fake_model, posted, book, send_text):
    posted("whitening-offer")
    book(chosen_option="1")
    fake_model.understandings = [understanding("off_topic", name="Asha")]
    assert "your phone number" in text_of(send_text("Asha"))


def test_emergency_comes_before_booking(fake_model, posted, book, send_text):
    posted("whitening-offer")
    book(chosen_option="1")
    fake_model.understandings = [understanding("emergency", name="Asha")]
    assert text_of(send_text("Asha, my tooth broke")) == TEMPLATES["emergency"]


def test_question_with_details_gets_an_answer_then_the_prompt(fake_model, posted, book):
    posted("whitening-offer")
    fake_model.answers = ["It is valid until 31 January 2027."]
    text = book(chosen_option="1", asks_question=True)
    answer, prompt = text.split("\n\n")
    assert answer == "It is valid until 31 January 2027."
    assert "To note your request" in prompt
    assert "Mode: campaign" in fake_model.answer_calls[0][0]


def test_booking_survives_a_failed_answer(fake_model, posted, book):
    posted("whitening-offer")
    fake_model.answers = [ModelError("boom")]
    text = book(chosen_option="1", asks_question=True)
    assert text.startswith(TEMPLATES["fallback"]) and "To note your request" in text


def test_details_are_never_logged(posted, book, caplog):
    caplog.set_level(logging.DEBUG)
    posted("whitening-offer")
    book("I am Asha 9876543210", chosen_option="1", **DETAILS)
    assert "Asha" not in caplog.text and "98765" not in caplog.text


@pytest.mark.parametrize(
    "choice, campaign_id, expected",
    [
        ("2", "whitening-offer", "Take-home whitening kit"),
        ("option 1", "whitening-offer", "In-office whitening"),
        ("take-home kit", "whitening-offer", "Take-home whitening kit"),
        ("whitening", "whitening-offer", ""),
        ("braces", "braces-aligners", "Braces consultation"),
        ("clear aligners", "braces-aligners", "Invisalign / clear aligners consultation"),
        ("1 pm to 3 pm", "checkup-camp", "1 PM to 3 PM"),
        ("teeth cleaning", "braces-aligners", "Teeth Cleaning"),
        ("implants", None, "Dental Implants"),
        ("pizza", None, ""),
        ("9", "whitening-offer", ""),
    ],
)
def test_resolve_option(choice, campaign_id, expected):
    data = load_data()
    assert resolve_option(choice, data.campaign(campaign_id or ""), data) == expected


@pytest.mark.parametrize(
    "date, time, ok",
    [
        ("2026-12-01", "09:00", True),
        ("2026-12-01", "19:59", True),
        ("2026-12-01", "08:59", False),
        ("2026-12-06", "11:00", True),
        ("2026-12-06", "17:00", False),
        ("2026-12-07", "", False),
    ],
)
def test_clinic_hours(date, time, ok):
    assert (check_clinic_hours(date, time, NOW, load_data()) is None) is ok
