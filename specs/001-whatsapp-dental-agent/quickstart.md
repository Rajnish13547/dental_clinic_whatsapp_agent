# Quickstart and Validation: Srishti Dental WhatsApp Agent

Setup and deployment steps are also in the [README](../../README.md).

## Prerequisites

- `uv`, Node 20.19 or later, and an Anthropic API key

## Environment

| Variable | Where | Example or default |
|---|---|---|
| `ANTHROPIC_API_KEY` | backend | secret, never committed |
| `ANTHROPIC_MODEL` | backend | `claude-haiku-5-5` |
| `ANTHROPIC_EFFORT` | backend | `low` |
| `FRONTEND_ORIGINS` | backend | `http://localhost:5173` |
| `VITE_API_BASE_URL` | frontend | `http://localhost:8000` |

## Run locally

```bash
cd backend
uv venv --python 3.12
uv pip install -r requirements.txt
cp .env.example .env        # then add the API key
uv run uvicorn app.main:app --reload --no-access-log --env-file .env
```

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

## Automated tests (no API key needed)

```bash
cd backend && uv run pytest
cd frontend && npm test
```

Expected: all tests pass.

## Health check

```bash
curl -s http://localhost:8000/health
```

Expected: `{"status":"ok","model_configured":true}`

## Validation scenarios

Run locally, then again on the live URLs.

| # | Do this | Expect |
|---|---|---|
| 1 | Open the website, tap the WhatsApp icon | Chat opens over the website, which stays visible and scrollable |
| 1a | In a new chat, tap Send without typing | The appointment message is sent; the assistant asks which treatment |
| 2 | Ask about services, timings and root canal price | Correct facts; no price figure, consultation offered |
| 3 | Send each of the three campaigns, then Random | Two buttons every time; older ones disabled |
| 4 | Tap "I'm Interested" | Campaign named, options listed, no personal details asked |
| 5 | Ask "Until when is it valid?" | That campaign's date |
| 6 | Choose an option, give name, phone and a Monday | Told the clinic is closed Monday |
| 7 | Give a valid day and time | Summary, "not confirmed or sent", clinic number |
| 8 | Send a campaign, tap "Not Interested" | At most three sentences, no offer |
| 9 | Ask about insurance, parking and the weather | "Not sure" or polite refusal; nothing invented |
| 10 | Refresh, ask "Which offer were we discussing?" | Messages remain; campaign remembered |
| 11 | Open a new tab, then duplicate a tab | Empty chat both times |
| 12 | Restart the backend, send a message | "A new chat has started" and a reply |
| 13 | Check backend logs | No message text or personal details |

## Accuracy check before submission

With a real API key, this asks at least 15 business and 10 off-topic or unanswerable questions
(SC-002, SC-003) plus the campaign journeys:

```bash
cd backend && uv run --env-file .env python -m scripts.accuracy_check
```

Expected: every check passes. Also compare the printed replies with the data files.

## Deployed checks

- Backend `/health` returns `ok` on its public URL.
- Frontend calls that URL, and refreshing `/chat` works.
- After 15 idle minutes on a free plan, the site wakes and replies within about a minute.
