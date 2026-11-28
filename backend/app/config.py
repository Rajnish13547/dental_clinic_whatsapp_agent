"""Settings read from environment variables."""

import os
from collections.abc import Mapping
from dataclasses import dataclass, field

EFFORT_LEVELS = ("low", "medium", "high", "xhigh", "max")
TRACING_VARIABLES = (
    "LANGSMITH_TRACING",
    "LANGSMITH_TRACING_V2",
    "LANGCHAIN_TRACING",
    "LANGCHAIN_TRACING_V2",
)


@dataclass(frozen=True)
class Settings:
    anthropic_api_key: str = field(default="", repr=False)
    model: str = "claude-haiku-5-5"
    effort: str = "low"
    frontend_origins: tuple[str, ...] = ("http://localhost:5173",)

    @property
    def model_configured(self) -> bool:
        return bool(self.anthropic_api_key)


def disable_tracing() -> None:
    """Hosted tracing would store conversations, so it is always switched off."""
    for name in TRACING_VARIABLES:
        os.environ[name] = "false"


def load_settings(env: Mapping[str, str] | None = None) -> Settings:
    env = os.environ if env is None else env
    effort = env.get("ANTHROPIC_EFFORT", "").strip() or "low"
    if effort not in EFFORT_LEVELS:
        raise ValueError(f"ANTHROPIC_EFFORT must be one of {', '.join(EFFORT_LEVELS)}")

    raw_origins = env.get("FRONTEND_ORIGINS", "") or "http://localhost:5173"
    origins = tuple(o.strip().rstrip("/") for o in raw_origins.split(",") if o.strip())
    if "*" in origins:
        raise ValueError("FRONTEND_ORIGINS must list exact origins, not *")

    return Settings(
        anthropic_api_key=env.get("ANTHROPIC_API_KEY", "").strip(),
        model=env.get("ANTHROPIC_MODEL", "").strip() or "claude-haiku-5-5",
        effort=effort,
        frontend_origins=origins,
    )
