"""Shared fixtures. No test needs an API key or the network."""

from datetime import datetime
from zoneinfo import ZoneInfo

import pytest
from fastapi.testclient import TestClient

from app.agent.llm import Understanding
from app.config import Settings
from app.main import create_app

SESSION_ID = "0b6f6c1e-2f55-4a3a-9a57-0d1f2a7c9e11"
NOW = datetime(2026, 11, 28, 10, 0, tzinfo=ZoneInfo("Asia/Kolkata"))


def understanding(intent: str = "business_question", **values) -> Understanding:
    fields = {
        "intent": intent,
        "asks_question": False,
        "chosen_option": "",
        "name": "",
        "phone": "",
        "preferred_date": "",
        "preferred_time": "",
        "declines_details": False,
    }
    return Understanding(**(fields | values))


class FakeModel:
    """Stands in for Claude. Queue results, or exceptions to be raised."""

    def __init__(self) -> None:
        self.understandings: list = []
        self.answers: list = []
        self.understand_calls: list = []
        self.answer_calls: list = []

    def understand(self, system, history):
        self.understand_calls.append((system, list(history)))
        result = self.understandings.pop(0) if self.understandings else understanding()
        if isinstance(result, Exception):
            raise result
        return result

    def answer(self, system, history):
        self.answer_calls.append((system, list(history)))
        result = self.answers.pop(0) if self.answers else "Happy to help."
        if isinstance(result, Exception):
            raise result
        return result


@pytest.fixture
def fake_model() -> FakeModel:
    return FakeModel()


@pytest.fixture
def settings() -> Settings:
    return Settings(anthropic_api_key="", frontend_origins=("http://localhost:5173",))


@pytest.fixture
def clock() -> dict:
    """Change clock["now"] to move time in a test."""
    return {"now": NOW}


@pytest.fixture
def client(fake_model, settings, clock) -> TestClient:
    return TestClient(create_app(settings=settings, model=fake_model, now=lambda: clock["now"]))


@pytest.fixture
def send_text(client):
    def send(text: str, session_id: str = SESSION_ID, expects_history: bool = False):
        return client.post(
            "/chat",
            json={
                "session_id": session_id,
                "expects_history": expects_history,
                "type": "text",
                "text": text,
            },
        )

    return send


@pytest.fixture
def send_campaign(client):
    def send(campaign_id: str, session_id: str = SESSION_ID):
        return client.post(
            f"/campaigns/{campaign_id}/send",
            json={"session_id": session_id, "expects_history": False},
        )

    return send


@pytest.fixture
def posted(send_campaign):
    """Sends a campaign and returns its chat message."""

    def send(campaign_id: str = "whitening-offer", session_id: str = SESSION_ID) -> dict:
        response = send_campaign(campaign_id, session_id)
        assert response.status_code == 200, response.text
        return response.json()["message"]

    return send


@pytest.fixture
def tap(client):
    def send(message: dict, action: str = "interested", session_id: str = SESSION_ID):
        return client.post(
            "/chat",
            json={
                "session_id": session_id,
                "expects_history": True,
                "type": "button",
                "button": {
                    "campaign_id": message["campaign"]["id"],
                    "campaign_message_id": message["campaign"]["campaign_message_id"],
                    "action": action,
                },
            },
        )

    return send


@pytest.fixture
def session_state(client):
    def read(session_id: str = SESSION_ID) -> dict:
        config = {"configurable": {"thread_id": session_id}}
        return client.app.state.graph.get_state(config).values

    return read


def text_of(response) -> str:
    assert response.status_code == 200, response.text
    return response.json()["replies"][0]["text"]
