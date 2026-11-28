# Srishti Dental WhatsApp Agent Constitution

## Core Principles

### I. Spec First (NON-NEGOTIABLE)

- Specifications MUST be written and committed before the code that implements them, and the
  commit history MUST show that order.
- `/specs` MUST contain:
  - `product-spec.md`: users, goals, journeys for both requirements, acceptance criteria.
  - `agent-spec.md`: persona and tone, scope and refusals, graph/state design, tools,
    prompts, conversation examples for each case.
  - `api-spec.md`: endpoints, request and response schemas.
  - `ui-spec.md`: screens, components, WhatsApp styling rules.
  - `tasks.md`: the plan as small, checkable tasks.
- These five files are authoritative. Spec Kit feature artifacts MUST NOT contradict them.
- A behaviour change MUST update the spec first.

*Rationale: spec-driven development is assessed, including whether code matches the specs.*

### II. Grounded Answers (NON-NEGOTIABLE)

- The agent MUST answer only from version-controlled data files that it reads.
- The data files MUST cover services, doctors, clinic address and hours, the appointment
  process, payment and insurance, FAQs and the campaigns.
- Business facts MUST come from the clinic knowledge base. Only campaign details are written
  for this project.
- When the data has no answer, the agent MUST say it is not sure and share the clinic
  contact, +91 73861 02171. This includes treatment prices, insurance, email, parking, unlisted
  treatment durations, Monday or after-hours emergencies, and years of experience (sources conflict).
- The clinic is in Madhapur, Hyderabad. It is closed Monday, open Tuesday to Saturday
  9 AM to 8 PM, and Sunday 11 AM to 5 PM. Other clinic locations or timings MUST NOT be used.
- Dr. A. Manasa is the only doctor named. Others MUST NOT be invented.
- The agent MUST NOT diagnose or give medical advice beyond the data. For emergencies it
  MUST tell the patient to call the clinic.
- The agent MUST NOT claim an appointment or slot is confirmed; it guides the patient to book.
- Off-topic requests MUST be declined politely and redirected to clinic matters.
- Tone MUST be polite, warm and concise.

*Rationale: a wrong clinic fact can mislead a patient, and invented facts fail evaluation.*

### III. Prices and Offers

- The agent MUST NOT quote, estimate, calculate or negotiate a price for any treatment or
  service. It MUST say costs are explained after a consultation and share the clinic contact.
- The only prices and discounts it may state are those stored for a campaign offer, and only
  when answering about that campaign.
- A message that states a campaign price MUST say the final cost is confirmed after
  consultation.

*Recorded differences (amended 2026-11-28 at the owner's request): the assignment asks for
service price ranges, but the knowledge base says none are published and the agent must never
quote one; the project follows the knowledge base. The clinic does not publish the campaigns:
their details were written for this assignment, which requires three. The clinic is real, so
they MUST be confirmed with the clinic before any real-world use.*

### IV. Campaign Context and Consent

- There MUST be three campaigns:

  | Campaign | Required details |
  |---|---|
  | Free Dental Check-up Camp | date, location, inclusions, slots |
  | Teeth Whitening Festive Offer | discount, price, validity, terms |
  | Braces and Aligners Consultation | free consultation, EMI options, doctor |

- Every campaign message MUST carry exactly two buttons: "I'm Interested" and
  "Not Interested".
- Campaign dates and validity MUST be in the future at submission, and event dates MUST fall
  on days the clinic is open.
- The agent MUST route between business Q&A mode and campaign mode. The most recently sent
  campaign is active, and free-text campaign questions MUST use its details. General business
  questions MUST still be answered.
- "I'm Interested": acknowledge, answer questions on offer, price, validity and eligibility,
  and guide toward booking.
- "Not Interested": reply politely and briefly, optionally ask the reason once, and MUST NOT
  push the campaign further unless the user raises it.

### V. WhatsApp Look and Simulation

- For this project the simulated chat stands in for the clinic's WhatsApp. The real WhatsApp
  Business API MUST NOT be used.
- The chat MUST look like WhatsApp: header with avatar and name, wallpaper, green outgoing
  and white incoming bubbles with tails, timestamps, tick marks, typing indicator, input bar.
- Reply buttons MUST render under campaign messages.
- A simulation panel outside the phone frame (or a simple sidebar) MUST offer three campaign
  buttons and a "Random campaign" button that picks one of the three.
- A triggered campaign MUST appear as sent by the clinic, and the tester MUST be able to try
  both reply buttons and free-text follow-ups on it.
- A mock clinic website MUST have a floating WhatsApp icon that opens the chat.
- The website MAY use the logo, photographs and public links published on the clinic's own
  website. It MUST NOT use stock pictures, pictures of patients or patient testimonials.

*Recorded difference (amended 2026-11-28 at the owner's request): these pictures and the Google
listing address come from srishtidentalclinic.com, not from the knowledge base. They belong to
the clinic, whose permission MUST be obtained before any real-world use.*

### VI. Session Memory (NON-NEGOTIABLE)

- Within a session the agent MUST remember earlier messages, the active campaign and the
  user's response to it.
- Memory MUST NOT carry over to a new session. Conversations MUST NOT be saved to a database,
  file or other long-term store.
- A session begins when the chat is first opened in a browser tab and ends when the tab is
  closed. A page refresh MUST keep the session and its visible messages.
- Each session MUST have a unique id. Memory MUST NOT leak between sessions.
- The backend holds memory in process memory and MUST run as a single process. If a restart
  loses it, the app MUST keep working and MUST show that a new chat has started.

*Rationale: the agent behaves like one continuous chat, without keeping patient conversations.*

### VII. Separated, Layered Architecture

- Frontend and backend MUST be separate and communicate only through the HTTP API.
- The React frontend MUST be component-based, with API calls kept in a service layer.
- The Python backend MUST separate API routes, agent logic and data access.
- Routing, grounding, campaign and memory rules MUST be enforced in the backend.
- The backend MUST expose `POST /chat`, `GET /campaigns`, `POST /campaigns/{id}/send` and a
  health check, with typed request and response models matching `api-spec.md`.
- `POST /chat` MUST accept a message or a button click with a session id. Button clicks MUST
  be structured fields, not guessed from text. A sent campaign MUST be tied to a session.

### VIII. Secure and Live

- API keys MUST come from environment variables and MUST NOT be committed or sent to the
  frontend. `.env` MUST be ignored by git.
- CORS MUST allow only configured frontend origins. Message length MUST be limited.
- Model errors, refusals, truncation and timeouts MUST produce a polite fallback with the
  clinic contact, never a raw error.
- Work is done only when the public frontend works end to end with the public backend. The
  frontend URL is the only item opened for grading.

## Technology Constraints

| Layer | Choice |
|---|---|
| Frontend | React (Vite), CSS or Tailwind; Vercel or Netlify |
| Backend | Python, FastAPI with Uvicorn; Render, Railway or similar |
| Agent | LangGraph with `langchain-anthropic` |
| Model | Claude Haiku 5.5, `claude-haiku-5-5`, configurable by environment variable |
| Memory | In-process, per session; no database |

- Model requests MUST NOT set `temperature`, `top_p`, `top_k`, a thinking token budget or an
  assistant prefill. Reasoning depth is set with the effort option.
- Replies MUST be built from text blocks only, and the stop reason MUST be checked.
- The app and agent MUST use the name "Srishti Dental Clinic".
- A new service or major dependency MUST be justified in a spec.

## Development Workflow and Quality Gates

- Order: constitution, specs, tasks, implementation. Tasks are ticked as completed.
- Code MUST be modular, readable, maintainable and testable.
- The app MUST be usable on desktop and mobile screens.
- New features MUST NOT break these principles.
- Automated tests MUST cover API behaviour, routing, campaign state, memory retention within
  a session and isolation between sessions, and run without a live API key.
- Before submission, all of these MUST pass on the live URLs:
  - The website icon opens chat; services and timings are answered correctly, and price
    questions lead to a consultation.
  - All three campaigns show both buttons, and the random trigger works.
  - After "I'm Interested", a follow-up answer reflects that campaign.
  - "Not Interested" gets a polite, brief reply.
  - Off-topic and unknown questions produce no invented facts.
  - The app still works after a refresh, and a new tab starts with empty memory.
- The public GitHub repository MUST include the code, `/specs` and a README with setup steps.

## Governance

- This constitution supersedes other project practices. Where it differs from the assignment
  or knowledge base, the difference MUST be recorded here.
- Amendments MUST state a reason, update affected specs, and bump the version: MAJOR for
  removed or redefined principles, MINOR for new or expanded rules, PATCH for wording.
- Each implementation plan and the pre-submission review MUST check compliance.

**Version**: 2.1.0 | **Ratified**: 2026-11-28 | **Last Amended**: 2026-11-28
