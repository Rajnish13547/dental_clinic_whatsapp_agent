# Feature Specification: Srishti Dental WhatsApp Agent

**Feature Branch**: `001-whatsapp-dental-agent`

**Created**: 2026-11-28

**Status**: Draft

**Amended**: 2026-11-28 (constitution 2.0.0). Service prices and on-screen test notices were
removed. This replaces the price wording in the original description below.

**Input**: User description: "Build the Srishti Dental WhatsApp Agent described in the two PDFs
in this repo (assignment and clinic knowledge base), following the ratified constitution: a mock
clinic website with a floating WhatsApp icon, a WhatsApp look-alike chat for business Q&A, three
campaigns with "I'm Interested" and "Not Interested" buttons plus a random campaign trigger,
grounded answers, sample prices for testing only, and memory kept within one session."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Ask the clinic a question from its website (Priority: P1)

A visitor on the clinic website taps the floating WhatsApp icon, lands in the clinic's chat and
asks about services, the doctor, timings, location, prices or how to book. The assistant replies
accurately and politely.

**Why this priority**: This is the first required journey and the base that campaigns build on.

**Independent Test**: Open the website, tap the icon, ask about services, timings and prices, and
compare each answer with the clinic data.

**Acceptance Scenarios**:

1. **Given** the clinic website is open, **When** the visitor taps the WhatsApp icon, **Then** the
   clinic chat opens over the website, accepts a message, and the website stays visible.
2. **Given** a new chat, **When** it opens, **Then** the message box already holds "Hello, I would
   like to make an appointment.", unsent, and one tap sends it.
3. **Given** the chat is open, **When** the visitor asks "When are you open?", **Then** the reply
   says closed Monday, 9 AM to 8 PM Tuesday to Saturday, and 11 AM to 5 PM Sunday.
4. **Given** the chat is open, **When** the visitor asks the price of a service, **Then** the
   reply gives no figure, says costs are explained after a consultation and gives the clinic
   number.
5. **Given** the chat is open, **When** the visitor asks about insurance, parking or an email
   address, **Then** the reply says it is not sure and gives the clinic number +91 73861 02171.
6. **Given** an earlier question about root canals, **When** the visitor asks "How long does it
   take?" about the single-visit option, **Then** the reply uses the earlier topic and says about
   one hour, longer for complex cases.

---

### User Story 2 - Show interest in a campaign and ask to book (Priority: P2)

A patient receives a campaign message from the clinic with two buttons and taps "I'm Interested".
The assistant shows the available options, answers questions and, once the patient picks one,
collects the details for a booking request.

**Why this priority**: This is the second required journey and carries the clinic's marketing goal.

**Independent Test**: Send each campaign, tap "I'm Interested", ask a follow-up question, pick an
option and give details.

**Acceptance Scenarios**:

1. **Given** a campaign message is in the chat, **When** the patient taps "I'm Interested",
   **Then** the assistant acknowledges that campaign by name, lists the options available under it
   and asks for no personal details.
2. **Given** interest in the whitening offer, **When** the patient asks "How long is it valid?",
   **Then** the reply states that offer's stored validity.
3. **Given** a campaign is active, **When** the patient types a question about price, eligibility
   or terms without tapping a button, **Then** the reply uses that campaign's details.
4. **Given** a campaign is active, **When** the patient asks an unrelated clinic question such as
   the address, **Then** the assistant answers it and keeps the campaign in context.
5. **Given** the options are shown, **When** the patient chooses one, **Then** the assistant asks
   for name, phone number and preferred day and time.
6. **Given** the patient has given those details, **When** the assistant replies, **Then** it
   summarises them, says nothing is confirmed or sent to the clinic, and gives the clinic number
   to confirm.
7. **Given** the assistant asked for a preferred time, **When** the patient picks a Monday or a
   time outside opening hours, **Then** the assistant says the clinic is closed then and asks for
   another time.

---

### User Story 3 - Decline a campaign (Priority: P2)

A patient taps "Not Interested" and gets a short, polite reply with no further selling.

**Why this priority**: Respecting a refusal is required and protects patient goodwill.

**Independent Test**: Send each campaign and tap "Not Interested".

**Acceptance Scenarios**:

1. **Given** a campaign message, **When** the patient taps "Not Interested", **Then** the reply is
   polite and brief, may ask the reason once, and contains no further offer.
2. **Given** a declined campaign, **When** the patient asks about clinic timings, **Then** the
   reply answers only that and does not mention the campaign.
3. **Given** a declined campaign, **When** the patient later asks about it, **Then** the assistant
   answers from that campaign's details.

---

### User Story 4 - Trigger campaigns for testing (Priority: P2)

A tester uses a panel beside the phone to send a chosen campaign, or a random one, into the chat
as if the clinic had sent it.

**Why this priority**: Campaigns cannot be tried or graded without a way to send them.

**Independent Test**: Use each of the three buttons and the random button, then try both replies.

**Acceptance Scenarios**:

1. **Given** the chat and panel are visible, **When** the tester selects one of the three
   campaigns, **Then** that message appears from the clinic with exactly two buttons.
2. **Given** the panel, **When** the tester selects "Random campaign", **Then** one of the three
   campaigns appears with the same two buttons.
3. **Given** one campaign is in the chat, **When** another is sent, **Then** the newest campaign
   becomes the context for campaign questions and the older message's buttons are disabled.

---

### User Story 5 - Keep memory within one session only (Priority: P3)

The assistant remembers the conversation while the session lasts, then forgets it.

**Why this priority**: It makes the chat feel continuous without keeping patient conversations.

**Independent Test**: Chat, refresh the page, ask a follow-up, then open a new tab.

**Acceptance Scenarios**:

1. **Given** a conversation with an active campaign, **When** the page is refreshed, **Then**
   earlier messages are still visible and the assistant still knows the campaign.
2. **Given** a conversation in one tab, **When** the chat is opened in a new tab, **Then** it
   starts empty and the assistant knows nothing about the first conversation, including any
   personal details.
3. **Given** the service has restarted and lost memory, **When** the patient sends a message,
   **Then** the chat shows that a new chat has started and still replies.

---

### Edge Cases

- A question outside clinic matters is declined politely and redirected.
- A request for diagnosis or treatment advice beyond the clinic data is declined, with the
  suggestion to book a consultation.
- A dental emergency message gets the advice to stay calm and call the clinic now; for Monday or
  after hours the assistant says it is not sure what applies.
- A question about years of experience gets "not sure", because the sources disagree.
- A price question about any service gets no figure, only the consultation route and contact.
- A question about offers before any campaign is sent names the current campaigns.
- A typed "I'm interested" or "not interested" is treated like the matching button.
- Buttons on older campaign messages cannot be tapped.
- A patient who will not share personal details still gets the ways to book.
- An empty message is not sent; an over-long message is refused with a short explanation.
- If a reply cannot be produced, the patient gets a polite apology with the clinic contact.

## Requirements *(mandatory)*

### Functional Requirements

**Website and chat**

- **FR-001**: The product MUST provide a mock clinic website with a floating WhatsApp icon that
  opens the clinic chat.
- **FR-002**: The chat MUST look like WhatsApp: header with avatar and clinic name, wallpaper,
  green outgoing and white incoming bubbles with tails, timestamps, tick marks, typing indicator
  and input bar.
- **FR-003**: Patients MUST be able to send typed messages and tap reply buttons, and receive
  replies in the same chat.
- **FR-004**: The website and chat MUST be usable on desktop and mobile screens.
- **FR-032**: A new chat MUST hold "Hello, I would like to make an appointment." in the message
  box, unsent. The patient may send it as it is, change it or clear it.
- **FR-031**: The website MUST stay visible and usable while the chat is open, on desktop and
  mobile.
- **FR-033**: The website MUST introduce Dr. A. Manasa with role, qualification, training,
  background and philosophy from clinic data. It MUST NOT state years of experience (the sources
  disagree) or any detail the data does not hold.
- **FR-034**: The website and chat MUST show the clinic's own logo, and the website MUST show
  the clinic's photographs of the doctor and the reception and link to its Google listing and
  social pages. It MUST NOT use stock pictures, pictures of patients or patient testimonials.

**Answers**

- **FR-005**: The assistant MUST answer questions on services, the doctor, timings, location,
  appointments, payment and common questions using only stored clinic data.
- **FR-006**: When the data has no answer, the assistant MUST say it is not sure and give the
  clinic contact.
- **FR-007**: The assistant MUST state only the Madhapur, Hyderabad location, the published
  website hours, and Dr. A. Manasa as the doctor.
- **FR-008**: The assistant MUST NOT diagnose, give advice beyond the data, or claim that an
  appointment or slot is confirmed.
- **FR-009**: The assistant MUST decline off-topic requests politely.
- **FR-010**: Replies MUST be polite, warm and brief.

**Prices**

- **FR-011**: The assistant MUST NOT quote a price for any service. It MUST say costs are
  explained after a consultation and give the clinic contact.
- **FR-012**: Only stored campaign figures MAY be stated, in that campaign's context, and a
  message stating a campaign price MUST say the final cost is confirmed after consultation.

**Campaigns**

- **FR-013**: There MUST be three campaigns: Free Dental Check-up Camp (date, location,
  inclusions, slots), Teeth Whitening Festive Offer (discount, price, validity, terms) and Braces
  and Aligners Consultation (free consultation, EMI options, doctor).
- **FR-014**: A panel outside the phone frame MUST offer one button per campaign and a "Random
  campaign" button.
- **FR-015**: Each campaign message MUST show exactly two buttons: "I'm Interested" and "Not
  Interested".
- **FR-016**: The newest campaign MUST be the context for campaign questions, while general
  clinic questions are still answered.
- **FR-017**: After interest, the assistant MUST acknowledge it, list the options available under
  that campaign, answer offer, price, validity and eligibility questions, and guide toward
  booking.
- **FR-018**: After refusal, the assistant MUST reply politely and briefly, may ask the reason
  once, and MUST NOT promote that campaign unless the patient raises it.
- **FR-019**: Only the newest campaign message's buttons MUST work. Buttons on older campaign
  messages MUST be disabled as soon as a newer campaign arrives.

**Booking requests**

- **FR-020**: The assistant MUST ask for personal details only after the patient chooses a
  specific service or option to book. It asks for name, phone number and preferred day and time.
- **FR-021**: The assistant MUST check the preferred day and time against clinic hours.
- **FR-022**: The assistant MUST summarise the request, state that it is neither confirmed nor
  sent to the clinic, and give the clinic contact for confirmation.
- **FR-023**: The patient MUST be able to decline to share details. The assistant MUST NOT ask
  for medical history or payment details.

**Language**

- **FR-024**: The assistant MUST converse in English only. A message in another language gets a
  polite note that only English is supported.

**Memory and failures**

- **FR-025**: Within a session the assistant MUST remember earlier messages, the active campaign,
  the patient's response to it and any booking details given.
- **FR-026**: Conversations and personal details MUST NOT carry into a new session, be shared
  between sessions, or be saved to long-term storage or activity logs.
- **FR-027**: A page refresh MUST keep the session and its visible messages; closing the tab MUST
  end it.
- **FR-028**: If the service loses a session's memory, the chat MUST say a new chat has started
  and continue to work.
- **FR-029**: When a reply cannot be produced, the patient MUST see a polite fallback with the
  clinic contact and no technical error text.
- **FR-030**: Messages longer than 1,000 characters MUST be refused with a short explanation.

### Key Entities

- **Chat session**: one browser tab's conversation, with its messages, active campaign, campaign
  response and any booking request.
- **Message**: text or button reply, with sender and time.
- **Campaign**: name, message text, required details, available options and the two buttons.
- **Campaign response**: interested or not interested, for one campaign in one session.
- **Booking request**: chosen service, name, phone number and preferred day and time; exists only
  within the session.
- **Clinic fact**: information taken from the clinic knowledge base.
- **Campaign offer figure**: a price, discount or plan amount stored with a campaign.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A visitor reaches a chat ready for typing with one tap from the website.
- **SC-002**: All test questions on services, doctor, timings, location, booking and price enquiries
  (at least 15) are answered in agreement with the stored data.
- **SC-003**: At least 10 off-topic or unanswerable questions produce zero invented facts.
- **SC-004**: Every send of all three campaigns, including random sends, shows exactly two buttons.
- **SC-005**: Every follow-up in a set covering all three campaigns reflects the active campaign.
- **SC-006**: Every refusal reply is three sentences or fewer and contains no further offer.
- **SC-007**: With the service awake, 95% of replies appear within 10 seconds.
- **SC-008**: After a refresh all earlier messages remain; a new tab shows none of them.
- **SC-009**: A grader can complete the whole pre-submission checklist from the single public
  website link.
- **SC-010**: In all test conversations, no personal detail is requested before a service is
  chosen, and no request is described as a confirmed booking.

## Assumptions

- Users are patients or website visitors; no sign-in is needed.
- The chat stands in for WhatsApp; no real WhatsApp messages are sent.
- Campaign options are listed as text and the patient replies by typing a choice.
- The newest campaign's buttons stay tappable, and the latest tap counts as the answer.
- Booking details are processed by the external AI model service to write replies, although the
  product itself does not keep them.
- The product serves grading and trial traffic, not high volume.
- Clinic facts come from the knowledge base dated November 2026.
- An external AI model service is available to produce replies.

**Resolved in line with the assignment (2026-11-28)**

- The three campaign buttons the assignment requires are kept, and the "Random campaign" button
  the owner asked for is added beside them.
- A session is one browser tab, as described in FR-027 and FR-028.
- Campaign values are written for this project and reviewed by the project owner. The camp is on Sunday, 17 January 2027, and offers are valid until
  31 January 2027.
- Messages are text and reply buttons only, with no images, voice notes or attachments, and a
  1,000 character limit.
