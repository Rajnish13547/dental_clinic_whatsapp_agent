import pytest

from .conftest import SESSION_ID

BUTTONS = [
    {"action": "interested", "label": "I'm Interested"},
    {"action": "not_interested", "label": "Not Interested"},
]
CAMPAIGN_IDS = ["checkup-camp", "whitening-offer", "braces-aligners"]


def test_lists_three_campaigns_with_two_buttons(client):
    campaigns = client.get("/campaigns").json()["campaigns"]
    assert [c["id"] for c in campaigns] == CAMPAIGN_IDS
    for campaign in campaigns:
        assert campaign["buttons"] == BUTTONS
        assert campaign["name"] and campaign["message"]


@pytest.mark.parametrize("campaign_id", CAMPAIGN_IDS)
def test_send_posts_the_campaign_as_the_clinic(fake_model, send_campaign, session_state, campaign_id):
    body = send_campaign(campaign_id).json()
    message = body["message"]
    assert body["active_campaign_id"] == campaign_id
    assert body["session_reset"] is False
    assert (message["sender"], message["type"]) == ("clinic", "campaign")
    assert message["campaign"]["id"] == campaign_id
    assert message["campaign"]["buttons"] == BUTTONS
    state = session_state()
    assert state["active_campaign_id"] == campaign_id
    assert state["active_campaign_message_id"] == message["campaign"]["campaign_message_id"]
    assert state["messages"][-1].content == message["text"]
    assert fake_model.understand_calls == [] and fake_model.answer_calls == []


def test_every_send_gets_a_new_message_id_and_becomes_active(posted, session_state):
    first = posted("whitening-offer")
    second = posted("whitening-offer")
    third = posted("braces-aligners")
    ids = {m["campaign"]["campaign_message_id"] for m in (first, second, third)}
    assert len(ids) == 3
    assert session_state()["active_campaign_id"] == "braces-aligners"


def test_campaign_belongs_to_one_session(posted, session_state):
    posted()
    assert session_state("5d1a2b3c-4e5f-4a1b-8c2d-9e0f1a2b3c4d") == {}


def test_unknown_campaign(send_campaign):
    response = send_campaign("nope")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "unknown_campaign"


def test_send_needs_a_session(client):
    response = client.post("/campaigns/checkup-camp/send", json={"session_id": SESSION_ID})
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "invalid_request"
