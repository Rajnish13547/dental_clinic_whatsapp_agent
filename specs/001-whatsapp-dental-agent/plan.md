# Implementation Plan: Srishti Dental WhatsApp Agent

**Branch**: `001-whatsapp-dental-agent` | **Date**: 2026-11-28 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/001-whatsapp-dental-agent/spec.md`

## Summary

A React web app shows a mock clinic website and a WhatsApp look-alike chat with a campaign
simulation panel. A FastAPI backend runs a LangGraph agent on Claude Haiku 5.5. Deterministic
graph nodes handle campaign buttons, booking requests, refusals and price checks; the model is
used to understand typed messages and to answer questions from version-controlled data files.
Memory is held in process, one thread per browser tab.

## Technical Context

**Language/Version**: Python 3.12 (backend); TypeScript with React (frontend); Node 24 locally

**Primary Dependencies**: FastAPI, Uvicorn, Pydantic, LangGraph, `langchain-anthropic`; React,
Vite. Exact versions are pinned when first installed.

**Storage**: No database. Read-only JSON data files; in-process session memory; browser tab
storage for visible messages.

**Testing**: pytest with a fake chat model (no API key); Vitest with React Testing Library

**Target Platform**: Modern desktop and mobile browsers; Linux web service

**Project Type**: Web application (frontend and backend)

**Performance Goals**: 95% of replies within 10 seconds while the service is awake (SC-007)

**Constraints**: Single backend process; message limit 1,000 characters; no conversation or
personal data in files, databases, logs or tracing tools

**Scale/Scope**: Grading and trial traffic; 2 screens; 4 endpoints; 3 campaigns

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | How the design meets it | Before | After |
|---|---|---|---|
| I. Spec First | Five authoritative files in `/specs`, written before code | Pass | Pass |
| II. Grounded Answers | Data files in the prompt, templates for fixed replies, reply guard | Pass | Pass |
| III. Prices and Offers | No service prices; the guard allows only the active campaign's figures | Pass | Pass |
| IV. Campaigns | Deterministic button handling, newest campaign is context | Pass | Pass |
| V. WhatsApp Look | Styling rules in `ui-spec.md`, panel with 3 + random | Pass | Pass |
| VI. Session Memory | In-memory checkpointer keyed by tab session id, one worker | Pass | Pass |
| VII. Architecture | Routes, agent and data layers; typed models; four endpoints | Pass | Pass |
| VIII. Secure and Live | Environment secrets, CORS list, length limit, fallbacks | Pass | Pass |
| Technology | Model settings and stop-reason handling as constrained | Pass | Pass |

No violations.

## Project Structure

### Documentation

```text
specs/
├── product-spec.md      # authoritative (assignment section 4)
├── agent-spec.md        # authoritative
├── api-spec.md          # authoritative
├── ui-spec.md           # authoritative
├── tasks.md             # authoritative task list
└── 001-whatsapp-dental-agent/
    ├── spec.md  plan.md  research.md  data-model.md  quickstart.md
    ├── contracts/       # points to the authoritative API and UI files
    └── checklists/
```

### Source Code

```text
backend/
├── app/
│   ├── main.py          # app, CORS, error handlers
│   ├── config.py        # environment settings
│   ├── api/             # routes and request/response models
│   ├── agent/           # state, graph, nodes, prompts, templates, model, guard, tools, sessions
│   └── data/            # loading and validating data files
├── data/                # clinic.json, campaigns.json
├── scripts/             # model smoke test, accuracy check
├── tests/
├── requirements.txt
├── .env.example
└── .python-version

frontend/
├── src/
│   ├── pages/           # website, chat simulator
│   ├── components/      # chat, website, simulation
│   ├── services/        # API client
│   ├── state/           # tab session and messages
│   ├── content/         # website copy
│   └── styles/
├── tests/
├── .env.example
└── vercel.json

README.md
.gitignore
```

**Structure Decision**: Separate `backend/` and `frontend/` folders, as Principle VII requires.

`app/logs.py` configures logging that records method, route, status and time only.

## Delivery Order

1. Commit the constitution and specs (no code).
2. Data files, then backend with tests.
3. Frontend with tests.
4. Local end-to-end check using [quickstart.md](quickstart.md).
5. Deploy backend (Render) and frontend (Vercel); run the checklist on the live URLs.

## Risks

| Risk | Effect | Handling |
|---|---|---|
| Free backend sleeps after 15 idle minutes | About 1 minute wake-up; memory lost | Wake on page load, long timeout, "new chat" notice; a paid always-on plan removes both |
| Public endpoint uses a paid API key | Unwanted spend | Length and session limits; set a spend limit in the Anthropic Console |
| The model reads a typed message differently from what was meant | Wrong route or date | The accuracy check repeats real journeys; run it after any prompt change |
| Campaign dates pass before grading | Offers look expired | Dates live in one data file and are easy to move |
| Booking details go to the model provider | Real details leave the app | No on-screen warning since constitution 2.0.0; review before deployment |
| Campaign offers appear under a real clinic's name with no notice | Visitors could believe them | Confirm with the clinic, or limit who gets the link |
