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
- [ ] T003 Create the backend skeleton with `backend/requirements.txt`, `backend/.python-version` (3.12) and `backend/.env.example` listing the variables in `quickstart.md`
- [ ] T004 [P] Scaffold React with TypeScript and Vite in `frontend/package.json` and add `frontend/.env.example`
- [ ] T005 Add pytest setup with a fake chat model fixture in `backend/tests/conftest.py`
- [ ] T006 Add Vitest and React Testing Library setup in `frontend/tests/setup.ts`

## Phase 2: Foundational (blocks all stories)

- [ ] T007 Smoke test effort `low` with JSON schema structured output in `backend/scripts/smoke_model.py` (needs an API key) and record the result under R5 in `specs/001-whatsapp-dental-agent/research.md`
- [ ] T008 [P] Transcribe the knowledge base into `backend/data/clinic.json` as listed under "Data files" in `data-model.md`
- [ ] T009 [P] Create `backend/data/sample_prices.json` from "Proposed sample data" in `data-model.md`, then ask the owner to review it
- [ ] T010 [P] Create `backend/data/campaigns.json` with the three campaigns from "Proposed sample data" in `data-model.md`
- [ ] T011 Write data validation tests in `backend/tests/test_data.py`
- [ ] T012 Implement data loading and start-up validation in `backend/app/data/repository.py`
- [ ] T013 [P] Implement environment settings, with hosted tracing off, in `backend/app/config.py`
- [ ] T014 [P] Define request, response and message models in `backend/app/api/schemas.py` per `api-spec.md` and `data-model.md` `Message.id`, `Message.sender`, `Message.type`, `Message.text`, `Message.campaign`, `Message.created_at`
- [ ] T015 [P] Define graph state in `backend/app/agent/state.py` per `data-model.md` `Session state.messages`, `Session state.active_campaign_id`, `Session state.active_campaign_message_id`, `Session state.campaign_responses`, `Session state.reason_asked`, `Session state.booking`
- [ ] T016 [P] Add the reply templates from `agent-spec.md` in `backend/app/agent/templates.py`
- [ ] T017 [P] Add the two prompts from `agent-spec.md` in `backend/app/agent/prompts.py`
- [ ] T018 Implement the model client (research R4, text blocks only, stop reason checked) in `backend/app/agent/llm.py`
- [ ] T019 Create the app with CORS, `GET /health` and the error format from `api-spec.md` in `backend/app/main.py`
- [ ] T020 [P] Add shared types in `frontend/src/types.ts` and the API client with a 75 second timeout in `frontend/src/services/api.ts`

**Checkpoint**: data loads, health check answers, test runners work.

## Phase 3: User Story 1 - Ask a question from the website (P1) 🎯 MVP

**Goal**: website icon opens a WhatsApp-style chat with accurate answers.

**Independent Test**: tap the icon, ask about timings, services, a price and insurance.

- [ ] T021 [P] [US1] Write figure guard tests in `backend/tests/test_guard.py`
- [ ] T022 [P] [US1] Write text chat tests (answers, refusals, emergency, non-English, length limit, fallback) in `backend/tests/test_chat_text.py`
- [ ] T023 [P] [US1] Write chat screen tests in `frontend/tests/chat.test.tsx`
- [ ] T024 [US1] Implement `verify_figures` in `backend/app/agent/tools.py`
- [ ] T025 [US1] Implement the guard node (unknown figures, sample label, failures) in `backend/app/agent/guard.py`
- [ ] T026 [P] [US1] Implement the `understand` node with the schema in `agent-spec.md` in `backend/app/agent/nodes/understand.py`
- [ ] T027 [P] [US1] Implement the `answer` node in business mode in `backend/app/agent/nodes/answer.py`
- [ ] T028 [P] [US1] Implement the `template_reply` node in `backend/app/agent/nodes/replies.py`
- [ ] T029 [US1] Build the text route of the graph with `InMemorySaver` in `backend/app/agent/graph.py`
- [ ] T030 [US1] Implement text messages for `POST /chat`, including `message_too_long` per `data-model.md` `Message.text`, in `backend/app/api/routes.py`
- [ ] T031 [US1] Add the styling rules from `ui-spec.md` in `frontend/src/styles/whatsapp.css`
- [ ] T032 [P] [US1] Draw an original doodle wallpaper in `frontend/src/styles/wallpaper.svg`
- [ ] T033 [P] [US1] Build bubbles with tails, time, ticks and safe text formatting in `frontend/src/components/chat/MessageBubble.tsx`
- [ ] T034 [P] [US1] Build the header in `frontend/src/components/chat/ChatHeader.tsx`
- [ ] T035 [P] [US1] Build the input bar with counter and limit in `frontend/src/components/chat/InputBar.tsx`
- [ ] T036 [P] [US1] Build the typing indicator in `frontend/src/components/chat/TypingIndicator.tsx`
- [ ] T037 [US1] Build the message list with date chip and auto scroll in `frontend/src/components/chat/MessageList.tsx`
- [ ] T038 [P] [US1] Build the phone frame in `frontend/src/components/chat/PhoneFrame.tsx`
- [ ] T039 [P] [US1] Build the demo notice in `frontend/src/components/DemoNotice.tsx`
- [ ] T040 [US1] Implement sending, typing and ticks in `frontend/src/state/useChat.ts`
- [ ] T041 [US1] Assemble the chat screen in `frontend/src/pages/ChatPage.tsx`
- [ ] T042 [P] [US1] Add website copy taken from the knowledge base in `frontend/src/content/clinic.ts`
- [ ] T043 [P] [US1] Build the floating icon in `frontend/src/components/website/FloatingWhatsAppButton.tsx`
- [ ] T044 [US1] Build the mock website in `frontend/src/pages/WebsitePage.tsx`
- [ ] T045 [US1] Wire the `/` and `/chat` routes in `frontend/src/App.tsx`

**Checkpoint**: Requirement 1 works locally.

## Phase 4: User Story 4 - Trigger campaigns (P2)

**Goal**: three campaign buttons and a random button post campaigns into the chat. Built before
User Stories 2 and 3 because they need a campaign in the chat.

**Independent Test**: send each campaign and a random one; check two buttons and older ones off.

- [ ] T046 [P] [US4] Write campaign endpoint tests in `backend/tests/test_campaigns_api.py`
- [ ] T047 [P] [US4] Write panel and button rendering tests in `frontend/tests/simulation.test.tsx`
- [ ] T048 [US4] Implement `send_campaign`, setting `data-model.md` `Session state.active_campaign_id` and `Session state.active_campaign_message_id`, in `backend/app/agent/nodes/campaign.py`
- [ ] T049 [US4] Add the campaign send route of the graph in `backend/app/agent/graph.py`
- [ ] T050 [US4] Implement `GET /campaigns` and `POST /campaigns/{id}/send` in `backend/app/api/routes.py`
- [ ] T051 [P] [US4] Build the panel with three buttons and "Random campaign" in `frontend/src/components/simulation/SimulationPanel.tsx`
- [ ] T052 [P] [US4] Build reply buttons with a disabled state in `frontend/src/components/chat/ReplyButtons.tsx`
- [ ] T053 [US4] Render campaign messages with reply buttons in `frontend/src/components/chat/MessageBubble.tsx`
- [ ] T054 [US4] Add campaign sending, random choice and disabling of older buttons in `frontend/src/state/useChat.ts`
- [ ] T055 [US4] Place the panel beside the phone, collapsible on mobile, in `frontend/src/pages/ChatPage.tsx`

**Checkpoint**: all campaigns can be triggered.

## Phase 5: User Story 2 - Interest and booking request (P2)

**Goal**: "I'm Interested" lists options, answers questions and collects a booking request.

**Independent Test**: tap interested, ask validity, pick an option, give a Monday, then a valid time.

- [ ] T056 [P] [US2] Write interest and campaign question tests in `backend/tests/test_interested.py`
- [ ] T057 [P] [US2] Write booking tests (hours, phone, decline, summary wording) in `backend/tests/test_booking.py`
- [ ] T058 [P] [US2] Write button tap tests in `frontend/tests/reply_buttons.test.tsx`
- [ ] T059 [US2] Implement `lookup_campaign`, including ended campaigns, in `backend/app/agent/tools.py`
- [ ] T060 [US2] Implement `check_clinic_hours` per `data-model.md` `Booking request.preferred_date` and `Booking request.preferred_time` in `backend/app/agent/tools.py`
- [ ] T061 [US2] Implement `build_booking_summary` in `backend/app/agent/tools.py`
- [ ] T062 [US2] Add the interested response to `campaign_response`, storing `data-model.md` `Session state.campaign_responses`, in `backend/app/agent/nodes/campaign.py`
- [ ] T063 [US2] Implement the booking node per `data-model.md` `Booking request.option`, `Booking request.name`, `Booking request.phone`, `Booking request.preferred_date`, `Booking request.preferred_time`, `Booking request.stage` in `backend/app/agent/nodes/booking.py`
- [ ] T064 [US2] Extend extraction of booking fields in `backend/app/agent/nodes/understand.py`
- [ ] T065 [US2] Add campaign mode to `backend/app/agent/nodes/answer.py`
- [ ] T066 [US2] Add button, booking and campaign question routes in `backend/app/agent/graph.py`
- [ ] T067 [US2] Implement button taps for `POST /chat`, including `stale_button`, in `backend/app/api/routes.py`
- [ ] T068 [US2] Send button taps as patient bubbles in `frontend/src/state/useChat.ts`

**Checkpoint**: the interested journey works end to end.

## Phase 6: User Story 3 - Decline a campaign (P2)

**Goal**: a short, polite reply and no further promotion.

**Independent Test**: tap "Not Interested", then ask about timings.

- [ ] T069 [US3] Write refusal tests (three sentences, no offer, reason asked once) in `backend/tests/test_not_interested.py`
- [ ] T070 [US3] Add the refusal response, using `data-model.md` `Session state.reason_asked` and resetting `Session state.booking`, in `backend/app/agent/nodes/campaign.py`
- [ ] T071 [US3] Leave a declined campaign out of business mode in `backend/app/agent/nodes/answer.py`
- [ ] T072 [US3] Route typed refusals in `backend/app/agent/graph.py`

**Checkpoint**: Requirement 2 is complete.

## Phase 7: User Story 5 - Session-only memory (P3)

**Goal**: memory lasts for one browser tab and no longer.

**Independent Test**: refresh, open a new tab, duplicate a tab, restart the backend.

- [ ] T073 [P] [US5] Write retention, isolation and reset tests in `backend/tests/test_sessions.py`
- [ ] T074 [P] [US5] Write tab storage and duplicate tab tests in `frontend/tests/session.test.ts`
- [ ] T075 [US5] Add per-session locking, the 500 session cap and the 40 message window from `data-model.md` `Session state.messages` in `backend/app/agent/sessions.py`
- [ ] T076 [US5] Handle `expects_history` and `session_reset` in `backend/app/api/routes.py`
- [ ] T077 [US5] Store the session id and messages in tab storage, with duplicate tab detection, in `frontend/src/state/session.ts`
- [ ] T078 [P] [US5] Build the system notice in `frontend/src/components/chat/SystemNotice.tsx`
- [ ] T079 [US5] Show the new chat notice and disable earlier buttons in `frontend/src/state/useChat.ts`

**Checkpoint**: all stories work locally.

## Phase 8: Polish, Deployment and Submission

- [ ] T080 Show the fallback bubble and the "Connecting to the clinic…" line in `frontend/src/state/useChat.ts`
- [ ] T081 Ping `/health` when the website loads in `frontend/src/pages/WebsitePage.tsx`
- [ ] T082 Log only status, route and timing in `backend/app/main.py`
- [ ] T083 Check mobile layout, accessible names, focus and contrast in `frontend/src/styles/whatsapp.css`
- [ ] T084 [P] Write setup, test and deployment steps in `README.md`
- [ ] T085 [P] Write at least 15 business and 10 unanswerable questions in `backend/scripts/accuracy_check.py`, run it with an API key and fix failures
- [ ] T086 [P] Add the single-page rewrite so `/chat` survives refresh in `frontend/vercel.json`
- [ ] T087 Run every local scenario in `specs/001-whatsapp-dental-agent/quickstart.md`
- [ ] T088 Deploy the backend to Render with one worker and its environment variables (owner account), following `README.md`
- [ ] T089 Deploy the frontend to Vercel with `VITE_API_BASE_URL`, then set `FRONTEND_ORIGINS` on Render, following `README.md`
- [ ] T090 Bring `specs/` in line with any behaviour that changed, starting with `specs/product-spec.md`
- [ ] T091 Run the live checks in `specs/001-whatsapp-dental-agent/quickstart.md`, confirm campaign dates are still in the future in `backend/data/campaigns.json`, and submit the frontend URL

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
