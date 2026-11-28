"""Checks that effort and JSON schema structured output work together on the live model.

Run from backend/:  uv run --env-file .env python -m scripts.smoke_model
This makes two small billed requests.
"""

import sys

from langchain_core.messages import HumanMessage

from app.agent.llm import ClaudeModel, ModelError
from app.config import disable_tracing, load_settings


def main() -> int:
    disable_tracing()
    settings = load_settings()
    if not settings.model_configured:
        print("ANTHROPIC_API_KEY is not set. Add it to backend/.env first.")
        return 2

    model = ClaudeModel(settings)
    print(f"model={settings.model} effort={settings.effort}")
    try:
        understanding = model.understand(
            "Classify the patient message. Leave unknown values empty.",
            [HumanMessage("What time do you open on Sunday?")],
        )
        print("structured output OK:", understanding.model_dump())
        reply = model.answer(
            "Reply in one short sentence.", [HumanMessage("Say hello to a patient.")]
        )
        print("plain reply OK:", reply)
    except ModelError as error:
        print("FAILED:", error)
        if error.__cause__ is not None:
            print("cause:", error.__cause__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
