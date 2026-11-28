"""Limits and ordering for the in-process session memory."""

import threading
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass, field

from langchain_core.messages import AnyMessage
from langgraph.checkpoint.base import BaseCheckpointSaver

MAX_SESSIONS = 500
MESSAGE_WINDOW = 40


def recent(messages: Sequence[AnyMessage]) -> list[AnyMessage]:
    """The part of a conversation that is sent to the model."""
    return list(messages[-MESSAGE_WINDOW:])


@dataclass
class _Session:
    lock: threading.Lock = field(default_factory=threading.Lock)
    users: int = 0


class SessionStore:
    """Runs one request at a time per session and removes the least recently used sessions."""

    def __init__(self, checkpointer: BaseCheckpointSaver, limit: int = MAX_SESSIONS) -> None:
        self._checkpointer = checkpointer
        self._limit = limit
        self._guard = threading.Lock()
        self._sessions: dict[str, _Session] = {}  # least recently used first

    def session_ids(self) -> list[str]:
        with self._guard:
            return list(self._sessions)

    @contextmanager
    def use(self, session_id: str) -> Iterator[None]:
        with self._guard:
            session = self._sessions.pop(session_id, None) or _Session()
            self._sessions[session_id] = session
            session.users += 1
            self._remove_excess()
        try:
            with session.lock:
                yield
        finally:
            with self._guard:
                session.users -= 1

    def _remove_excess(self) -> None:
        excess = len(self._sessions) - self._limit
        if excess <= 0:
            return
        idle = [key for key, session in self._sessions.items() if session.users == 0]
        for key in idle[:excess]:
            del self._sessions[key]
            self._checkpointer.delete_thread(key)
