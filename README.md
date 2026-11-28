# Srishti Dental Clinic WhatsApp Agent

A simulated WhatsApp Business assistant for Srishti Dental Clinic, Madhapur, Hyderabad. It answers
patient questions from the clinic website and follows up on marketing campaigns. The real
WhatsApp Business API is not used.

- **Frontend:** React, TypeScript, Vite
- **Backend:** Python, FastAPI
- **Agent:** LangGraph with `langchain-anthropic`, Claude Haiku 5.5

Built with spec-driven development: start with [specs/](specs/) and the
[constitution](.specify/memory/constitution.md). The website's look is described in
[DESIGN.md](DESIGN.md).

## What it does

| Feature | Behaviour |
|---|---|
| Website to chat | The floating WhatsApp icon, or "Book an appointment", opens a WhatsApp-style chat over the website |
| First message | "Hello, I would like to make an appointment." waits unsent; one tap sends it |
| Business questions | Answered only from the clinic data; "not sure" with the clinic number otherwise |
| Treatment prices | Never quoted, because the clinic publishes none; a consultation is offered |
| Campaigns | Three campaigns plus "Random campaign", each with "I'm Interested" and "Not Interested" |
| Interest | Lists the options, answers questions and notes a booking request, never confirmed |
| Refusal | Short and polite; no further promotion unless the patient asks |
| Memory | One browser tab is one session; a refresh keeps it; nothing is stored long term |

## Project layout

```text
backend/     FastAPI app, agent graph, data files, tests, scripts
frontend/    website, chat, campaign panel, tests
specs/       product, agent, API and UI specifications, tasks and design notes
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

### Environment variables

| Variable | Where | Default |
|---|---|---|
| `ANTHROPIC_API_KEY` | backend | none; keep it secret |
| `ANTHROPIC_MODEL` | backend | `claude-haiku-5-5` |
| `ANTHROPIC_EFFORT` | backend | `low` |
| `FRONTEND_ORIGINS` | backend | `http://localhost:5173`; comma separated, no `*` |
| `VITE_API_BASE_URL` | frontend | `http://localhost:8000`; public, never a secret |

## Test

No API key or network is needed:

```bash
cd backend && uv run pytest
cd frontend && npm test && npm run build
```

Two scripts call the live model and cost money:

```bash
cd backend
uv run --env-file .env python -m scripts.smoke_model       # 2 requests
uv run --env-file .env python -m scripts.accuracy_check    # about 100 requests, a few US cents
```

The accuracy check asks business, unanswerable and campaign questions and prints every reply.
Its checks are text patterns, so read the replies as well.

## Deploy

Push the repository to a public GitHub repository first. Never commit `.env`.

### 1. Backend on Render

Create a **Web Service** from the repository:

| Setting | Value |
|---|---|
| Root Directory | `backend` |
| Runtime | Python |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `uvicorn app.main:app --host 0.0.0.0 --port $PORT --workers 1 --no-access-log` |
| Health Check Path | `/health` |
| Instances | 1 |

Environment variables: `ANTHROPIC_API_KEY`, `ANTHROPIC_MODEL=claude-haiku-5-5`,
`ANTHROPIC_EFFORT=low`, and `PYTHON_VERSION` set to a full 3.12 release such as `3.12.11`.

Keep one worker and one instance: session memory lives inside the process.

Check that `https://<your-service>.onrender.com/health` returns
`{"status":"ok","model_configured":true}`.

### 2. Frontend on Vercel

Import the same repository:

| Setting | Value |
|---|---|
| Root Directory | `frontend` |
| Framework Preset | Vite |
| Environment variable | `VITE_API_BASE_URL=https://<your-service>.onrender.com` |

`frontend/vercel.json` makes `/chat` work after a refresh. The API address is built into the
site, so redeploy after changing it.

### 3. Connect them

On Render, set `FRONTEND_ORIGINS` to the Vercel production address, exactly, without a trailing
slash, and redeploy. Preview deployments have other addresses and are refused unless listed.

## Check before submitting

On the live addresses:

- [ ] The website icon opens the chat; services and timings are right; price questions lead to a
      consultation.
- [ ] All three campaigns show both buttons, and "Random campaign" works.
- [ ] After "I'm Interested", a follow-up answer reflects that campaign.
- [ ] "Not Interested" gets a polite, brief reply.
- [ ] Off-topic and unknown questions produce no invented facts.
- [ ] The app works after a refresh, and a new tab starts empty.
- [ ] Campaign dates in `backend/data/campaigns.json` are still in the future. The camp is on
      17 January 2027 and the offers end on 31 January 2027.

Submit the frontend address.

## Good to know

- **Campaigns:** the clinic does not publish them. Their dates, prices and terms were written for
  this assignment. The app shows no notice saying so and uses the clinic's real name and phone
  number, so confirm them with the clinic before sharing the link widely.
- **Pictures:** the logo and the photographs of the doctor and reception come from the clinic's
  own website. Ask the clinic's permission before real-world use.
- **Privacy:** conversations and booking details are held in memory only, but they are sent to
  Anthropic to produce replies. The app does not warn visitors about this.
- **Cost:** the backend is public and uses your API key. Set a spend limit in the Anthropic
  Console.
- **Free hosting:** a free Render service sleeps after 15 idle minutes and takes about a minute
  to wake. Memory is lost then, and the chat says a new one has started.
- **Price check:** replies are blocked if they state a figure that does not belong to the newest
  campaign. It cannot tell which option of that campaign a figure belongs to.
