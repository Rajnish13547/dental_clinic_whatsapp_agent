"""FastAPI application. Run with one worker, because memory is held in the process."""

import logging
import time
from collections.abc import Callable
from datetime import datetime

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from langgraph.checkpoint.memory import InMemorySaver

from app.agent.graph import build_graph, india_now
from app.agent.llm import AssistantModel, ClaudeModel
from app.agent.sessions import MAX_SESSIONS, SessionStore
from app.api.errors import ApiError, error_response
from app.api.routes import router
from app.config import Settings, disable_tracing, load_settings
from app.data.repository import ClinicData, load_data
from app.logs import configure_logging, request_logger

logger = logging.getLogger("app")


def create_app(
    settings: Settings | None = None,
    model: AssistantModel | None = None,
    data: ClinicData | None = None,
    now: Callable[[], datetime] = india_now,
    session_limit: int = MAX_SESSIONS,
) -> FastAPI:
    disable_tracing()
    configure_logging()
    settings = settings or load_settings()
    data = data or load_data()

    app = FastAPI(title="Srishti Dental Clinic assistant")
    app.state.settings = settings
    app.state.data = data
    # In-process memory only: it is lost on restart and never written to disk.
    memory = InMemorySaver()
    app.state.graph = build_graph(model or ClaudeModel(settings), data, memory, now=now)
    app.state.sessions = SessionStore(memory, session_limit)
    app.include_router(router)

    @app.exception_handler(ApiError)
    async def api_error(_: Request, error: ApiError):
        return error_response(error.status, error.code, error.message)

    @app.exception_handler(RequestValidationError)
    async def invalid_request(_: Request, error: RequestValidationError):
        if any(item["type"] == "message_too_long" for item in error.errors()):
            return error_response(422, "message_too_long", "Messages can be at most 1,000 characters.")
        return error_response(422, "invalid_request", "The request is not valid.")

    @app.middleware("http")
    async def log_and_hide_errors(request: Request, call_next):
        started = time.perf_counter()
        try:
            response = await call_next(request)
        except Exception as error:
            # Only the type is logged: messages could contain patient text.
            logger.error("unhandled %s", type(error).__name__)
            response = error_response(500, "server_error", "Something went wrong. Please try again.")
        # The route template, never the address: an address could carry private values.
        route = getattr(request.scope.get("route"), "path", "unmatched")
        milliseconds = (time.perf_counter() - started) * 1000
        request_logger.info(
            "%s %s %s %.0fms", request.method, route, response.status_code, milliseconds
        )
        return response

    # Added last so that it also wraps error responses.
    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(settings.frontend_origins),
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type"],
    )
    return app


app = create_app()
