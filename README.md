# Dental Clinic WhatsApp Agent

An AI assistant that answers patient enquiries and follows up on marketing campaigns in a
WhatsApp-style chat, built for Srishti Dental Clinic, Hyderabad, with **LangGraph, Claude,
FastAPI and React**.

**[Try the live demo](https://dental-clinic-wa-agent-fe.onrender.com)** · [Specifications](specs/) ·
[API health check](https://dental-clinic-whatsapp-agent.onrender.com/health)

> The demo runs on free hosting, so the first reply can take about a minute while the backend wakes.

> This is a course assignment, not an official product of the clinic. WhatsApp is simulated (the
> WhatsApp Business API is not used), and the campaign offers, prices and dates are fictional.

![Clinic website with the floating WhatsApp button](docs/screenshots/website.png)

| Patient enquiry | Campaign message | Follow-up question |
|---|---|---|
| ![The assistant answering a question about Sunday timings](docs/screenshots/chat-enquiry.png) | ![A teeth whitening offer with two reply buttons](docs/screenshots/campaign-offer.png) | ![The assistant listing options and answering how long the offer is valid](docs/screenshots/campaign-followup.png) |

## The problem

A clinic gets the same questions repeatedly and sends promotions that need follow-up. An assistant
can handle both, but only if it does not invent prices, give medical advice or pretend that an
appointment is booked. Those limits shape the design.

## What it does

- **Answers enquiries** about services, timings and location from the clinic's data. When the data
  has no answer, it says it is not sure and gives the clinic's number.
- **Follows up campaigns.** Three sample campaigns can be sent into the chat, each with "I'm
  Interested" and "Not Interested" buttons. Later answers refer to the newest campaign.
- **Takes booking requests** by collecting a service, name, phone number, day and time, and checking
  them against clinic hours. A request is never described as confirmed.
- **Respects a refusal** with a short, polite reply and no further promotion unless asked.
- **Stays in scope.** Emergencies, medical advice, off-topic and non-English messages get fixed,
  pre-written replies.

## How it works

```mermaid
flowchart LR
    UI["React chat UI"] -->|HTTPS| API["FastAPI"]
    API --> E{"Event type"}
    E -->|campaign sent| S["Send campaign<br/>(no model)"]
    E -->|button tap| R["Campaign response<br/>(no model)"]
    E -->|typed message| U["Understand<br/>(Claude, structured output)"]
    U -->|interest| R
    U -->|urgent or off topic| T["Fixed reply"]
    U -->|booking| B["Booking checks"]
    U -->|question| A["Answer<br/>(Claude)"]
    B -->|also asked a question| A
    A --> G["Guard"]
```

The diagram shows the main routes through the [agent graph](backend/app/agent/graph.py).

| Design decision | Why |
|---|---|
| The model classifies, then code routes | Routing and booking rules are predictable and testable |
| Campaign sends and button taps skip the model | Fixed actions are instant, free and consistent |
| A [guard](backend/app/agent/guard.py) checks model answers | A reply quoting a figure that is not allowed is replaced with "not sure" |
| Clinic facts live in [versioned data files](backend/data/) | Answers are grounded in data that can be reviewed |
| Treatment prices are never quoted | The clinic publishes none, so a consultation is offered |
| Memory lasts one browser tab and is held in process | Conversations are not written to disk, and hosted tracing is switched off |

## Tech stack

| Layer | Tools |
|---|---|
| Agent | LangGraph, `langchain-anthropic`, Claude Haiku 5.5 |
| Backend | Python 3.12, FastAPI, Pydantic |
| Frontend | React 19, TypeScript, Vite |
| Tests | pytest, Vitest, Testing Library |
| Hosting | Render (web service and static site) |

## Spec-driven development

The specifications were written and committed before the code, using the
[Spec Kit](https://github.com/github/spec-kit) workflow and a project
[constitution](.specify/memory/constitution.md).

| Document | Covers |
|---|---|
| [Product spec](specs/product-spec.md) | Requirements and scope |
| [Agent spec](specs/agent-spec.md) | Agent behaviour, prompts and replies |
| [API spec](specs/api-spec.md) | Contract between frontend and backend |
| [UI spec](specs/ui-spec.md) and [design notes](DESIGN.md) | Screens, components and styling |
| [Tasks](specs/tasks.md) | Build plan and progress |

## Project layout

```text
backend/     FastAPI app, agent graph, data files, tests, scripts
frontend/    clinic website, chat, campaign panel, tests
specs/       specifications, tasks and design notes
docs/        screenshots
```

## Run locally

You need [uv](https://docs.astral.sh/uv/), Node 20.19 or later and an Anthropic API key.

Backend:

```bash
cd backend
uv venv --python 3.12
uv pip install -r requirements.txt
cp .env.example .env        # then add ANTHROPIC_API_KEY to .env
uv run uvicorn app.main:app --reload --no-access-log --env-file .env
```

Frontend, in a second terminal:

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

Open <http://localhost:5173>.

| Variable | Where | Default |
|---|---|---|
| `ANTHROPIC_API_KEY` | backend | none; keep it secret |
| `ANTHROPIC_MODEL` | backend | `claude-haiku-5-5` |
| `ANTHROPIC_EFFORT` | backend | `low` |
| `FRONTEND_ORIGINS` | backend | `http://localhost:5173`; comma separated, no `*` |
| `VITE_API_BASE_URL` | frontend | `http://localhost:8000`; public, never a secret |

## Test

The test suites need no API key or network:

```bash
cd backend && uv run pytest
cd frontend && npm test && npm run build
```

Two optional scripts call the live model and cost money:

```bash
cd backend
uv run --env-file .env python -m scripts.smoke_model       # 2 requests
uv run --env-file .env python -m scripts.accuracy_check    # about 100 requests, a few US cents
```

The accuracy check asks business, unanswerable and campaign questions and prints every reply. Its
checks are text patterns, so read the replies as well.

## Deploy on Render

| Setting | Backend (Web Service) | Frontend (Static Site) |
|---|---|---|
| Root Directory | `backend` | `frontend` |
| Build Command | `pip install -r requirements.txt` | `npm install && npm run build` |
| Start Command | `uvicorn app.main:app --host 0.0.0.0 --port $PORT --workers 1 --no-access-log` | not needed |
| Publish Directory | not needed | `dist` |
| Environment | `ANTHROPIC_API_KEY`, `PYTHON_VERSION` (a full 3.12 release), `FRONTEND_ORIGINS` (the frontend address, no trailing slash) | `VITE_API_BASE_URL` (the backend address) |
| Other | Health check path `/health`; one instance | Rewrite `/*` to `/index.html` |

Keep one worker and one instance, because session memory lives inside the process. The API address
is built into the frontend, so redeploy it after changing the address.

## Limitations

- Booking requests are not sent to the clinic or saved; the patient is asked to call.
- A restart or an idle sleep of the free backend clears all conversations.
- Messages are sent to Anthropic to produce replies, and the app does not tell visitors this.
- The guard cannot tell which option within a campaign a price belongs to.
- Campaign dates are fixed in [campaigns.json](backend/data/campaigns.json) and end in January 2027.
- The logo and photographs come from the clinic's own website and need its permission before any
  real-world use.
- The backend is public and uses the owner's API key, so set a spend limit.
