import pytest

from app.agent.guard import guard_reply
from app.agent.templates import PRICE_LABEL, TEMPLATES
from app.agent.tools import verify_figures
from app.data.repository import load_data


@pytest.fixture(scope="module")
def data():
    return load_data()


@pytest.mark.parametrize(
    "reply",
    [
        "A root canal is ₹4,000.",
        "It costs 4,000 to 8,000 rupees.",
        "It is Rs. 500/- only.",
        "We can offer 25% off.",
        "It costs about 3,200.",
        "It is 2 lakh rupees.",
        "Whitening is ₹9,000.",
    ],
)
def test_no_figure_is_allowed_outside_a_campaign(data, reply):
    assert guard_reply(reply, data) == TEMPLATES["not_sure"]


@pytest.mark.parametrize(
    "campaign_id, reply",
    [
        ("whitening-offer", "There is 25% off: in-office is ₹9,000, regular ₹12,000."),
        ("whitening-offer", "The take-home kit is Rs 5,250 (regular 7,000 rupees)."),
        ("braces-aligners", "No-cost EMI applies to plans of INR 30,000 or more."),
        ("braces-aligners", "EMI starts at ₹30 thousand."),
        ("braces-aligners", "EMI needs a minimum plan of 30000."),
    ],
)
def test_campaign_figures_pass_with_the_consultation_note(data, campaign_id, reply):
    checked = guard_reply(reply, data, data.campaign(campaign_id))
    assert checked == f"{reply}\n{PRICE_LABEL}"


@pytest.mark.parametrize(
    "campaign_id, reply",
    [
        ("whitening-offer", "EMI applies from ₹30,000."),
        ("whitening-offer", "In-office is ₹3,500."),
        ("whitening-offer", "We can offer 40% off."),
        ("whitening-offer", "You save ₹3,000."),
        ("braces-aligners", "Braces are ₹30,000 to ₹70,000."),
        ("checkup-camp", "The camp costs ₹100."),
    ],
)
def test_other_figures_are_blocked_inside_a_campaign(data, campaign_id, reply):
    assert guard_reply(reply, data, data.campaign(campaign_id)) == TEMPLATES["not_sure"]


@pytest.mark.parametrize(
    "reply",
    [
        "We are open 9:00 AM to 8:00 PM, Tuesday to Saturday.",
        "Please call 73861 02171 or 040 484 431 46.",
        "The clinic reports 6,000+ smiles transformed since 2015.",
        "Braces take roughly 12 months or longer.",
        "Costs are explained after a consultation.",
        "The number 30000 on its own, outside a campaign.",
    ],
)
def test_ordinary_numbers_are_left_alone(data, reply):
    assert guard_reply(reply, data) == reply


def test_note_is_not_added_twice(data):
    reply = f"In-office is ₹9,000.\n{PRICE_LABEL}"
    assert guard_reply(reply, data, data.campaign("whitening-offer")) == reply


def test_verify_figures_names_what_is_not_allowed(data):
    whitening = data.campaign("whitening-offer")
    assert verify_figures("₹9,000 now, ₹123 later, 99% sure", data, whitening) == ["123", "99%"]


def test_known_limit_a_campaign_figure_is_accepted_for_either_option(data):
    # The guard proves a figure belongs to the campaign, not to the option mentioned.
    whitening = data.campaign("whitening-offer")
    assert verify_figures("The take-home kit is ₹9,000.", data, whitening) == []
