# Research: Srishti Dental WhatsApp Agent

Date: 2026-11-28. No open "NEEDS CLARIFICATION" items remain.

## R1. Agent framework

- **Decision**: LangGraph with an explicit state graph.
- **Rationale**: The assignment requires routing between business Q&A and campaign modes; a graph
  makes the routes visible and testable.
- **Alternatives**: A single LangChain chain (routing hidden in the prompt); a model-driven tool
  agent (less predictable for refusals and booking).

## R2. Session memory

- **Decision**: `InMemorySaver` checkpointer with `thread_id` set to the tab's session id.
- **Rationale**: LangGraph keeps each thread's history in RAM and loses it on restart, which is
  exactly the required behaviour.
- **Alternatives**: SQLite or Postgres checkpointers (forbidden by Principle VI); client-sent
  history (memory rules would sit in the frontend).
- **Source**: <https://docs.langchain.com/oss/python/langgraph/add-memory>

## R3. Knowledge access

- **Decision**: Load the whole clinic data into the system prompt. No vector database.
- **Rationale**: The knowledge base is six pages, so retrieval would add failure modes and a
  dependency without benefit.
- **Alternatives**: Embeddings with retrieval; one tool call per topic.

## R4. Model settings

- **Decision**: `claude-haiku-5-5` from `ANTHROPIC_MODEL`, effort `low`, `max_tokens` 2048, no
  sampling parameters, 30 second timeout, one retry.
- **Rationale**: Short factual replies need speed. Haiku 5.5 rejects non-default sampling
  parameters and thinking budgets, and thinks adaptively, so only text blocks are shown.
- **Alternatives**: Default `medium` effort (use if accuracy tests fail at `low`).

## R5. Understanding typed messages

- **Decision**: One structured call using `with_structured_output(..., method="json_schema")`,
  then a second call only when a free-form answer is needed.
- **Rationale**: The default method relies on forced tool calling; the JSON schema method uses
  the model's structured output feature.
- **Offline check (2026-11-28)**: With `langchain-anthropic` 1.7.13 the request carries both
  `output_config.effort` and `output_config.format`, and no sampling parameters.
- **Live check (2026-11-28)**: `backend/scripts/smoke_model.py` passed on `claude-haiku-5-5`
  with effort `low`, for both structured output and a plain reply.
- **Source**:
  <https://reference.langchain.com/python/langchain-anthropic/chat_models/ChatAnthropic/with_structured_output>

## R6. Fixed replies

- **Decision**: Button replies, booking prompts and summaries, refusals, emergency and fallback
  messages are templates filled from data.
- **Rationale**: They carry strict rules (brief, no offer, never confirmed) that templates meet
  every time, with no delay.
- **Alternatives**: Model-written replies with prompt rules only.

## R7. Price protection

- **Decision**: A guard node checks every currency amount and percentage in a model reply against
  the active campaign's stored figures. In business mode none are allowed. A disallowed figure
  replaces the reply with the "not sure" message; a campaign figure gets the consultation note.
- **Rationale**: Prompt rules alone cannot guarantee Principle III.
- **Also checked**: Numbers with thousands separators and no currency sign, apart from figures
  that appear in the clinic data. A campaign amount written as a bare number still gets the note.
- **Known limit**: Within a campaign, the guard cannot tell whether a figure belongs to the right
  option. Small bare numbers without a currency sign are not checked.
- **Alternatives**: A second model call to review replies (slower and not deterministic).

## R8. Browser session

- **Decision**: Session id and messages in `sessionStorage`. A `BroadcastChannel` check gives a
  duplicated tab a new id and an empty chat.
- **Rationale**: Tab storage survives refresh and ends with the tab, but duplication copies it.
- **Alternatives**: `localStorage` (shared across tabs); memory only (lost on refresh).
- **Known limit**: A browser that restores closed tabs may restore tab storage.

## R9. Detecting lost memory

- **Decision**: The client sends `expects_history`. If it is true and the thread is unknown, the
  response sets `session_reset`.
- **Rationale**: Only the client knows a conversation existed before a restart.

## R10. Hosting

- **Decision**: Frontend on Vercel with a rewrite so `/chat` survives refresh. Backend on Render
  as one Uvicorn worker, Python version pinned.
- **Rationale**: Both are named in the assignment. A free Render service sleeps after 15 minutes
  without traffic and takes about a minute to wake.
- **Alternatives**: Netlify, Railway. Keep-awake pinging is not used.
- **Sources**: <https://render.com/docs/free>, <https://render.com/docs/python-version>

## R11. Tracing and logs

- **Decision**: Hosted tracing (for example LangSmith) stays off. Logs record status, route and
  timing only.
- **Rationale**: Traces or message logs would store conversations and personal details.
- **How**: The server's access log is off; the app logs method, route template, status and time.
  Model and HTTP library loggers are held at warning level, so debug settings cannot print
  request bodies.

## R12. Frontend language and routing

- **Decision**: TypeScript; two routes handled without a routing library.
- **Rationale**: Types mirror the API models; two screens do not justify another dependency.

## R13. Local Python

- **Decision**: Create the environment with `uv` using Python 3.12.
- **Rationale**: The system Python is 3.9.6, which is too old for current LangChain packages.

## R14. Live results (2026-11-28)

- **Accuracy check**: 52 of 52 checks passed on `claude-haiku-5-5` at effort `low`, at about
  US$0.03 a run. Replies took about 1 to 4 seconds in the local runs (SC-007).
- **Local scenarios**: 21 of 21 quickstart checks passed in a headless browser.
- **Found and fixed**: dates and amounts written for machines; "Saturday" read as today; older
  campaigns recalled in campaign mode, which the guard then blocked.
- **Note**: Results come from single runs; a model's wording and classification can vary.
