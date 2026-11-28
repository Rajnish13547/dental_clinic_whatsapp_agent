"""Logging that never records conversations: method, route, status and time only."""

import logging

# These libraries can print request bodies at debug level.
QUIET_LOGGERS = ("anthropic", "httpx", "httpcore", "langchain", "langsmith")

request_logger = logging.getLogger("app.requests")


def configure_logging() -> None:
    app_logger = logging.getLogger("app")
    app_logger.setLevel(logging.INFO)
    if not app_logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
        app_logger.addHandler(handler)
    for name in QUIET_LOGGERS:
        logging.getLogger(name).setLevel(logging.WARNING)
