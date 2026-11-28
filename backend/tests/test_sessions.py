import threading

from fastapi.testclient import TestClient
from langgraph.checkpoint.memory import InMemorySaver

from app.agent.sessions import MAX_SESSIONS, MESSAGE_WINDOW, SessionStore
from app.main import create_app

from .conftest import NOW, SESSION_ID, text_of, understanding

OTHER = "5d1a2b3c-4e5f-4a1b-8c2d-9e0f1a2b3c4d"
THIRD = "7c9e6679-7425-40de-944b-e07fc1f90ae7"


def test_limits_match_the_data_model():
    assert (MAX_SESSIONS, MESSAGE_WINDOW) == (500, 40)


def test_a_session_keeps_messages_campaign_and_answer(fake_model, posted, tap, send_text, session_state):
    tap(posted("braces-aligners"))
    send_text("Hello", expects_history=True)
    state = session_state()
    assert state["active_campaign_id"] == "braces-aligners"
    assert state["campaign_responses"] == {"braces-aligners": "interested"}
    assert state["messages"][1].content == "I'm Interested"
    assert state["messages"][-2].content == "Hello"


def test_sessions_are_isolated(fake_model, posted, send_text, session_state):
    posted("whitening-offer")
    fake_model.understandings = [understanding("booking", chosen_option="1", name="Asha")]
    send_text("book")
    send_text("hello", session_id=OTHER)
    other = session_state(OTHER)
    assert "active_campaign_id" not in other and "booking" not in other
    assert not any("Asha" in m.content for m in other["messages"])


def test_only_the_latest_messages_go_to_the_model(fake_model, send_text):
    for number in range(25):
        send_text(f"question {number}", expects_history=number > 0)
    history = fake_model.answer_calls[-1][1]
    assert len(history) == MESSAGE_WINDOW
    assert history[-1].content == "question 24"


def test_known_session_is_not_reported_as_reset(send_text):
    assert send_text("one").json()["session_reset"] is False
    assert send_text("two", expects_history=True).json()["session_reset"] is False


def test_first_message_of_a_new_session_is_not_a_reset(send_text):
    assert send_text("one", expects_history=False).json()["session_reset"] is False


def test_lost_memory_is_reported_and_the_chat_goes_on(settings, fake_model, send_text):
    send_text("before the restart")
    # A restarted service has no memory.
    restarted = TestClient(create_app(settings=settings, model=fake_model, now=lambda: NOW))
    request = {"session_id": SESSION_ID, "expects_history": True, "type": "text", "text": "again"}
    first = restarted.post("/chat", json=request).json()
    assert first["session_reset"] is True and first["replies"]
    assert restarted.post("/chat", json=request).json()["session_reset"] is False
    assert [m.content for m in fake_model.answer_calls[-2][1]] == ["again"]


def test_campaign_send_reports_lost_memory(client):
    response = client.post(
        "/campaigns/checkup-camp/send", json={"session_id": SESSION_ID, "expects_history": True}
    )
    assert response.json()["session_reset"] is True


def test_tap_after_lost_memory_is_handled(posted, tap, session_state):
    message = posted("whitening-offer", session_id=OTHER)
    # The same tap arrives for a session the server does not know.
    response = tap(message, session_id=THIRD)
    assert response.json()["session_reset"] is True
    assert "Here are the options" in text_of(response)
    state = session_state(THIRD)
    assert state["active_campaign_id"] == "whitening-offer"
    assert state["campaign_responses"] == {"whitening-offer": "interested"}


def test_unknown_session_without_history_still_refuses_a_tap(client, posted):
    message = posted(session_id=OTHER)
    response = client.post(
        "/chat",
        json={
            "session_id": THIRD,
            "expects_history": False,
            "type": "button",
            "button": {
                "campaign_id": message["campaign"]["id"],
                "campaign_message_id": message["campaign"]["campaign_message_id"],
                "action": "not_interested",
            },
        },
    )
    assert response.status_code == 409


def limited_client(settings, fake_model, limit):
    app = create_app(settings=settings, model=fake_model, now=lambda: NOW, session_limit=limit)
    client = TestClient(app)

    def say(session_id, expects_history=False):
        return client.post(
            "/chat",
            json={
                "session_id": session_id,
                "expects_history": expects_history,
                "type": "text",
                "text": "hi",
            },
        ).json()

    return say


def test_the_least_recently_used_session_is_removed(settings, fake_model):
    say = limited_client(settings, fake_model, limit=2)
    say(SESSION_ID)
    say(OTHER)
    say(SESSION_ID, expects_history=True)  # now OTHER is the oldest
    say(THIRD)
    assert say(SESSION_ID, expects_history=True)["session_reset"] is False
    assert say(OTHER, expects_history=True)["session_reset"] is True


def test_a_session_in_use_is_never_removed():
    store = SessionStore(InMemorySaver(), limit=1)
    with store.use("a"):
        with store.use("b"):
            assert store.session_ids() == ["a", "b"]
    with store.use("c"):
        assert store.session_ids() == ["c"]


def run_while_holding(store, holder, other):
    """True if a second request for `other` can run while `holder` is busy."""
    done = threading.Event()

    def second():
        with store.use(other):
            done.set()

    with store.use(holder):
        thread = threading.Thread(target=second)
        thread.start()
        ran = done.wait(0.2)
    thread.join(timeout=2)
    assert done.is_set()
    return ran


def test_requests_for_one_session_run_one_at_a_time():
    store = SessionStore(InMemorySaver())
    assert run_while_holding(store, "a", "a") is False
    assert run_while_holding(store, "a", "b") is True


def test_stale_tap_is_still_refused_in_a_known_session(posted, tap):
    old = posted("whitening-offer")
    posted("braces-aligners")
    assert tap(old).status_code == 409
