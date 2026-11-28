---
description: "Implementation tasks for the Srishti Dental WhatsApp Agent"
---

# Tasks: Srishti Dental WhatsApp Agent

**Input**: [product-spec.md](product-spec.md), [agent-spec.md](agent-spec.md),
[api-spec.md](api-spec.md), [ui-spec.md](ui-spec.md), and the design documents in
`specs/001-whatsapp-dental-agent/`. Short names such as `data-model.md` refer to that folder.

**Tests**: Included, because the constitution requires them. They run without an API key. Write
each story's tests first and see them fail.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can run in parallel with its neighbours (different files, no unfinished dependency)
- **[Story]**: user story from `spec.md`

## Phase 1: Setup

- [X] T001 Initialise git and ignore `.env`, `.venv`, `node_modules`, `dist`, `__pycache__` and `.claude/settings.local.json` in `.gitignore`
- [X] T002 Remove the change report comment from `.specify/memory/constitution.md`, then commit only the constitution, `specs/` and Spec Kit files, before any code
- [X] T003 Create the backend skeleton with `backend/requirements.txt`, `backend/.python-version` (3.12) and `backend/.env.example` listing the variables in `quickstart.md`
- [X] T004 [P] Scaffold React with TypeScript and Vite in `frontend/package.json` and add `frontend/.env.example`
- [X] T005 Add pytest setup with a fake chat model fixture in `backend/tests/conftest.py`
- [X] T006 Add Vitest and React Testing Library setup in `frontend/tests/setup.ts`

## Phase 2: Foundational (blocks all stories)

- [X] T007 Smoke test effort `low` with JSON schema structured output in `backend/scripts/smoke_model.py` (needs an API key) and record the result under R5 in `specs/001-whatsapp-dental-agent/research.md`
- [X] T008 [P] Transcribe the knowledge base into `backend/data/clinic.json` as listed under "Data files" in `data-model.md`
- [X] T009 [P] Withdrawn: the service price data was removed by T093 (see `data-model.md`)
- [X] T010 [P] Create `backend/data/campaigns.json` with the three campaigns from "Campaign data" in `data-model.md`
- [X] T011 Write data validation tests in `backend/tests/test_data.py`
- [X] T012 Implement data loading and start-up validation in `backend/app/data/repository.py`
- [X] T013 [P] Implement environment settings, with hosted tracing off, in `backend/app/config.py`
- [X] T014 [P] Define request, response and message models in `backend/app/api/schemas.py` per `api-spec.md` and `data-model.md` `Message.id`, `Message.sender`, `Message.type`, `Message.text`, `Message.campaign`, `Message.created_at`
- [X] T015 [P] Define graph state in `backend/app/agent/state.py` per `data-model.md` `Session state.messages`, `Session state.active_campaign_id`, `Session state.active_campaign_message_id`, `Session state.campaign_responses`, `Session state.reason_asked`, `Session state.booking`
- [X] T016 [P] Add the reply templates from `agent-spec.md` in `backend/app/agent/templates.py`
- [X] T017 [P] Add the two prompts from `agent-spec.md` in `backend/app/agent/prompts.py`
- [X] T018 Implement the model client (research R4, text blocks only, stop reason checked) in `backend/app/agent/llm.py`
- [X] T019 Create the app with CORS, `GET /health` and the error format from `api-spec.md` in `backend/app/main.py`
- [X] T020 [P] Add shared types in `frontend/src/types.ts` and the API client with a 75 second timeout in `frontend/src/services/api.ts`

**Checkpoint**: data loads, health check answers, test runners work.

## Phase 3: User Story 1 - Ask a question from the website (P1) 🎯 MVP

**Goal**: website icon opens a WhatsApp-style chat with accurate answers.

**Independent Test**: tap the icon, ask about timings, services, a price and insurance.

- [X] T021 [P] [US1] Write figure guard tests in `backend/tests/test_guard.py`
- [X] T022 [P] [US1] Write text chat tests (answers, refusals, emergency, non-English, length limit, fallback) in `backend/tests/test_chat_text.py`
- [X] T023 [P] [US1] Write chat screen tests in `frontend/tests/chat.test.tsx`
- [X] T024 [US1] Implement `verify_figures` in `backend/app/agent/tools.py`
- [X] T025 [US1] Implement the guard node (disallowed figures, consultation note, failures) in `backend/app/agent/guard.py`
- [X] T026 [P] [US1] Implement the `understand` node with the schema in `agent-spec.md` in `backend/app/agent/nodes/understand.py`
- [X] T027 [P] [US1] Implement the `answer` node in business mode in `backend/app/agent/nodes/answer.py`
- [X] T028 [P] [US1] Implement the `template_reply` node in `backend/app/agent/nodes/replies.py`
- [X] T029 [US1] Build the text route of the graph with `InMemorySaver` in `backend/app/agent/graph.py`
- [X] T030 [US1] Implement text messages for `POST /chat`, including `message_too_long` per `data-model.md` `Message.text`, in `backend/app/api/routes.py`
- [X] T031 [US1] Add the styling rules from `ui-spec.md` in `frontend/src/styles/whatsapp.css`
- [X] T032 [P] [US1] Draw an original doodle wallpaper in `frontend/src/styles/wallpaper.svg`
- [X] T033 [P] [US1] Build bubbles with tails, time, ticks and safe text formatting in `frontend/src/components/chat/MessageBubble.tsx`
- [X] T034 [P] [US1] Build the header in `frontend/src/components/chat/ChatHeader.tsx`
- [X] T035 [P] [US1] Build the input bar with counter and limit in `frontend/src/components/chat/InputBar.tsx`
- [X] T036 [P] [US1] Build the typing indicator in `frontend/src/components/chat/TypingIndicator.tsx`
- [X] T037 [US1] Build the message list with date chip and auto scroll in `frontend/src/components/chat/MessageList.tsx`
- [X] T038 [P] [US1] Build the phone frame in `frontend/src/components/chat/PhoneFrame.tsx`
- [X] T039 [P] [US1] Withdrawn: the on-screen notice was removed by T094 (see `ui-spec.md`)
- [X] T040 [US1] Implement sending, typing and ticks in `frontend/src/state/useChat.ts`
- [X] T041 [US1] Assemble the chat screen in `frontend/src/pages/ChatPage.tsx`
- [X] T042 [P] [US1] Add website copy taken from the knowledge base in `frontend/src/content/clinic.ts`
- [X] T043 [P] [US1] Build the floating icon in `frontend/src/components/website/FloatingWhatsAppButton.tsx`
- [X] T044 [US1] Build the mock website in `frontend/src/pages/WebsitePage.tsx`
- [X] T045 [US1] Wire the `/` and `/chat` routes in `frontend/src/App.tsx`

**Checkpoint**: Requirement 1 works locally.

## Phase 4: User Story 4 - Trigger campaigns (P2)

**Goal**: three campaign buttons and a random button post campaigns into the chat. Built before
User Stories 2 and 3 because they need a campaign in the chat.

**Independent Test**: send each campaign and a random one; check two buttons and older ones off.

- [X] T046 [P] [US4] Write campaign endpoint tests in `backend/tests/test_campaigns_api.py`
- [X] T047 [P] [US4] Write panel and button rendering tests in `frontend/tests/simulation.test.tsx`
- [X] T048 [US4] Implement `send_campaign`, setting `data-model.md` `Session state.active_campaign_id` and `Session state.active_campaign_message_id`, in `backend/app/agent/nodes/campaign.py`
- [X] T049 [US4] Add the campaign send route of the graph in `backend/app/agent/graph.py`
- [X] T050 [US4] Implement `GET /campaigns` and `POST /campaigns/{id}/send` in `backend/app/api/routes.py`
- [X] T051 [P] [US4] Build the panel with three buttons and "Random campaign" in `frontend/src/components/simulation/SimulationPanel.tsx`
- [X] T052 [P] [US4] Build reply buttons with a disabled state in `frontend/src/components/chat/ReplyButtons.tsx`
- [X] T053 [US4] Render campaign messages with reply buttons in `frontend/src/components/chat/MessageBubble.tsx`
- [X] T054 [US4] Add campaign sending, random choice and disabling of older buttons in `frontend/src/state/useChat.ts`
- [X] T055 [US4] Place the panel beside the phone, collapsible on mobile, in `frontend/src/pages/ChatPage.tsx`

**Checkpoint**: all campaigns can be triggered.

## Phase 5: User Story 2 - Interest and booking request (P2)

**Goal**: "I'm Interested" lists options, answers questions and collects a booking request.

**Independent Test**: tap interested, ask validity, pick an option, give a Monday, then a valid time.

- [X] T056 [P] [US2] Write interest and campaign question tests in `backend/tests/test_interested.py`
- [X] T057 [P] [US2] Write booking tests (hours, phone, decline, summary wording) in `backend/tests/test_booking.py`
- [X] T058 [P] [US2] Write button tap tests in `frontend/tests/reply_buttons.test.tsx`
- [X] T059 [US2] Implement `lookup_campaign`, including ended campaigns, in `backend/app/agent/tools.py`
- [X] T060 [US2] Implement `check_clinic_hours` per `data-model.md` `Booking request.preferred_date` and `Booking request.preferred_time` in `backend/app/agent/tools.py`
- [X] T061 [US2] Implement `build_booking_summary` in `backend/app/agent/tools.py`
- [X] T062 [US2] Add the interested response to `campaign_response`, storing `data-model.md` `Session state.campaign_responses`, in `backend/app/agent/nodes/campaign.py`
- [X] T063 [US2] Implement the booking node per `data-model.md` `Booking request.option`, `Booking request.name`, `Booking request.phone`, `Booking request.preferred_date`, `Booking request.preferred_time`, `Booking request.stage` in `backend/app/agent/nodes/booking.py`
- [X] T064 [US2] Extend extraction of booking fields in `backend/app/agent/nodes/understand.py`
- [X] T065 [US2] Add campaign mode to `backend/app/agent/nodes/answer.py`, passing the active campaign to the guard in `backend/app/agent/guard.py`
- [X] T066 [US2] Add button, booking and campaign question routes in `backend/app/agent/graph.py`
- [X] T067 [US2] Implement button taps for `POST /chat`, including `stale_button`, in `backend/app/api/routes.py`
- [X] T068 [US2] Send button taps as patient bubbles in `frontend/src/state/useChat.ts`

**Checkpoint**: the interested journey works end to end.

## Phase 6: User Story 3 - Decline a campaign (P2)

**Goal**: a short, polite reply and no further promotion.

**Independent Test**: tap "Not Interested", then ask about timings.

- [X] T069 [US3] Write refusal tests (three sentences, no offer, reason asked once) in `backend/tests/test_not_interested.py`
- [X] T070 [US3] Add the refusal response, using `data-model.md` `Session state.reason_asked` and resetting `Session state.booking`, in `backend/app/agent/nodes/campaign.py`
- [X] T071 [US3] Leave a declined campaign out of business mode in `backend/app/agent/nodes/answer.py`
- [X] T072 [US3] Route typed refusals in `backend/app/agent/graph.py`

**Checkpoint**: Requirement 2 is complete.

## Phase 7: User Story 5 - Session-only memory (P3)

**Goal**: memory lasts for one browser tab and no longer.

**Independent Test**: refresh, open a new tab, duplicate a tab, restart the backend.

- [X] T073 [P] [US5] Write retention, isolation and reset tests in `backend/tests/test_sessions.py`
- [X] T074 [P] [US5] Write tab storage and duplicate tab tests in `frontend/tests/session.test.ts`
- [X] T075 [US5] Add per-session locking, the 500 session cap and the 40 message window from `data-model.md` `Session state.messages` in `backend/app/agent/sessions.py`
- [X] T076 [US5] Handle `expects_history` and `session_reset` in `backend/app/api/routes.py`
- [X] T077 [US5] Store the session id and messages in tab storage, with duplicate tab detection, in `frontend/src/state/session.ts`
- [X] T078 [P] [US5] Build the system notice in `frontend/src/components/chat/SystemNotice.tsx`
- [X] T079 [US5] Show the new chat notice and disable earlier buttons in `frontend/src/state/useChat.ts`

**Checkpoint**: all stories work locally.

## Phase 8: Polish, Deployment and Submission

- [X] T080 Show the fallback bubble and the "Connecting to the clinic…" line in `frontend/src/state/useChat.ts`
- [X] T081 Ping `/health` when the website loads in `frontend/src/pages/WebsitePage.tsx`
- [X] T082 Log only status, route and timing in `backend/app/main.py`
- [X] T083 Check mobile layout, accessible names, focus and contrast in `frontend/src/styles/whatsapp.css`
- [X] T084 [P] Write setup, test and deployment steps in `README.md`
- [X] T085 [P] Write at least 15 business and 10 unanswerable questions in `backend/scripts/accuracy_check.py`, run it with an API key and fix failures
- [X] T086 [P] Add the single-page rewrite so `/chat` survives refresh in `frontend/vercel.json`
- [X] T087 Run every local scenario in `specs/001-whatsapp-dental-agent/quickstart.md`
- [ ] T088 Deploy the backend to Render with one worker and its environment variables (owner account), following `README.md`
- [ ] T089 Deploy the frontend to Vercel with `VITE_API_BASE_URL`, then set `FRONTEND_ORIGINS` on Render, following `README.md`
- [X] T090 Bring `specs/` in line with any behaviour that changed, starting with `specs/product-spec.md`
- [ ] T091 Run the live checks in `specs/001-whatsapp-dental-agent/quickstart.md`, confirm campaign dates are still in the future in `backend/data/campaigns.json`, and submit the frontend URL

## Amendment 2026-11-28: no service prices or test notices (constitution 2.0.0)

Done after T045 and before T046.

- [X] T092 Amend `.specify/memory/constitution.md` and the files in `specs/`
- [X] T093 Remove service prices; allow only campaign figures in `backend/app/agent/tools.py`
- [X] T094 Remove the on-screen notices from `frontend/src/pages/ChatPage.tsx` and the website

## Change request: floating chat and website restyle

Requested after the first build; done before deployment.

- [X] T095 Update `specs/ui-spec.md` and the requirements, and write `DESIGN.md`
- [X] T096 Write chat window tests in `frontend/tests/chat.test.tsx`
- [X] T097 Float the chat over the website in `frontend/src/components/chat/ChatWindow.tsx`
- [X] T098 Restyle the website in `frontend/src/pages/WebsitePage.tsx` and `frontend/src/styles/website.css`
- [X] T099 Check desktop, tablet, phone and keyboard use in a browser, then update `README.md`

## Change request: opening message and website details

- [X] T100 Add the opening message and website elements to `specs/ui-spec.md`, `specs/agent-spec.md` and `DESIGN.md`
- [X] T101 Write opening message tests in `backend/tests/test_opening.py` and `frontend/tests/opening.test.tsx`
- [X] T102 Recognise the opening message in `backend/app/agent/nodes/understand.py`
- [X] T103 Offer the opening message in `frontend/src/components/chat/InputBar.tsx` and `frontend/src/state/useChat.ts`
- [X] T104 Add icons, buttons and a footer in `frontend/src/pages/WebsitePage.tsx`
- [X] T105 Check every screen size in a browser

## Change request: doctor profile

- [X] T106 Add the doctor section to `specs/001-whatsapp-dental-agent/spec.md`, `specs/product-spec.md`, `specs/ui-spec.md` and `DESIGN.md`
- [X] T107 Write doctor section tests in `frontend/tests/website.test.tsx`
- [X] T108 Show the doctor in `frontend/src/pages/WebsitePage.tsx` from `frontend/src/content/clinic.ts`
- [X] T109 Check the section on every screen size in a browser

## Change request: pictures and links from the clinic website

- [X] T110 Amend the constitution (v2.1.0) and update `specs/001-whatsapp-dental-agent/spec.md`, `specs/product-spec.md`, `specs/ui-spec.md` and `DESIGN.md`
- [X] T111 Write picture and link tests in `frontend/tests/website.test.tsx`
- [X] T112 Add the clinic's pictures to `frontend/src/assets/clinic/` and show them in `frontend/src/pages/WebsitePage.tsx`, `frontend/src/components/chat/ChatHeader.tsx` and `frontend/index.html`
- [ ] T113 Check every screen size in a browser (stopped early: the two shortest phone-sized and
  keyboard-only checks were not repeated after the pictures were added)

## Dependencies & Execution Order

- Setup → Foundational → US1 → US4 → US2 → US3 → US5 → Polish.
- US2 and US3 need US4. US5 needs the chat and endpoints from US1 and US4.
- Tests come before the code they cover. Update the spec before changing behaviour.
- Tasks that edit the same file (`graph.py`, `routes.py`, `tools.py`, `useChat.ts`) run in order.

## Parallel Examples

- Foundational: T008, T009 and T010 together; T013 to T017 together.
- US1: tests T021 to T023; nodes T026 to T028; components T032 to T036.
- US4: T046 with T047; T051 with T052.
- US2: tests T056 to T058.
- US5: T073 with T074.

## Implementation Strategy

1. **MVP**: Setup, Foundational and US1, which meet Requirement 1. Stop and test.
2. Add US4, US2 and US3 to meet Requirement 2.
3. Add US5, then polish, deploy and check the live URLs.
4. Commit after each task or small group, and tick the box.
