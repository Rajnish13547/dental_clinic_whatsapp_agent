"""The only place that talks to the model."""

import logging
from collections.abc import Sequence
from typing import Any, Literal, Protocol

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import AnyMessage, HumanMessage, SystemMessage
from pydantic import BaseModel

from app.config import Settings

logger = logging.getLogger(__name__)

MAX_TOKENS = 2048
TIMEOUT_SECONDS = 30
MAX_RETRIES = 1
COMPLETE_STOP_REASONS = (None, "end_turn", "stop_sequence")

Intent = Literal[
    "business_question",
    "campaign_question",
    "interested",
    "not_interested",
    "decline_reason",
    "booking",
    "emergency",
    "medical_advice",
    "off_topic",
    "non_english",
]


class Understanding(BaseModel):
    """What the patient's latest message means. Unknown values are empty strings."""

    intent: Intent
    asks_question: bool
    chosen_option: str
    name: str
    phone: str
    preferred_date: str
    preferred_time: str
    declines_details: bool


class ModelError(Exception):
    """The model gave no usable reply. The message never contains patient text."""


class AssistantModel(Protocol):
    def understand(self, system: str, history: Sequence[AnyMessage]) -> Understanding: ...

    def answer(self, system: str, history: Sequence[AnyMessage]) -> str: ...


def trim_history(history: Sequence[AnyMessage]) -> list[AnyMessage]:
    """A request must start with a patient message, so leading clinic messages are dropped."""
    messages = list(history)
    while messages and not isinstance(messages[0], HumanMessage):
        messages.pop(0)
    return messages


def _check_complete(response: Any) -> None:
    reason = response.response_metadata.get("stop_reason")
    if reason not in COMPLETE_STOP_REASONS:
        raise ModelError(f"reply stopped early: {reason}")


class ClaudeModel:
    """Claude through langchain-anthropic. No sampling settings, thinking budget or prefill."""

    def __init__(self, settings: Settings, chat: Any | None = None) -> None:
        self._settings = settings
        self._chat = chat

    @property
    def chat(self) -> Any:
        if self._chat is None:
            if not self._settings.model_configured:
                raise ModelError("ANTHROPIC_API_KEY is not set")
            self._chat = ChatAnthropic(
                model=self._settings.model,
                api_key=self._settings.anthropic_api_key,
                effort=self._settings.effort,
                max_tokens=MAX_TOKENS,
                timeout=TIMEOUT_SECONDS,
                max_retries=MAX_RETRIES,
            )
        return self._chat

    def understand(self, system: str, history: Sequence[AnyMessage]) -> Understanding:
        try:
            structured = self.chat.with_structured_output(
                Understanding, method="json_schema", include_raw=True
            )
            result = structured.invoke([SystemMessage(system), *trim_history(history)])
            _check_complete(result["raw"])
        except ModelError:
            raise
        except Exception as error:
            raise ModelError(f"model call failed: {type(error).__name__}") from error
        if not isinstance(result["parsed"], Understanding):
            raise ModelError("reply did not match the schema")
        return result["parsed"]

    def answer(self, system: str, history: Sequence[AnyMessage]) -> str:
        try:
            response = self.chat.invoke([SystemMessage(system), *trim_history(history)])
            _check_complete(response)
            # .text joins the text blocks only; thinking blocks are never shown.
            text = str(response.text).strip()
        except ModelError:
            raise
        except Exception as error:
            raise ModelError(f"model call failed: {type(error).__name__}") from error
        if not text:
            raise ModelError("reply was empty")
        return text
