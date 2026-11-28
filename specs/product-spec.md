# Product Specification: Srishti Dental Clinic WhatsApp Agent

Detailed requirements (FR) and success criteria (SC) are in
[001-whatsapp-dental-agent/spec.md](001-whatsapp-dental-agent/spec.md).

## Overview

Srishti Dental Clinic (Madhapur, Hyderabad) wants an assistant on its WhatsApp Business Account
that answers patient questions and follows up on marketing campaigns. The real WhatsApp Business
API is not used: a web app simulates the whole experience.

## Users

| User | Needs |
|---|---|
| Website visitor or patient | Quick, accurate answers and a clear way to book |
| Campaign recipient | Offer details, an easy yes or no, no pressure |
| Tester or grader | Trigger campaigns and try every path from one link |
| Clinic owner | No invented facts, a polite tone, patients guided to book |

## Goals

1. Answer business questions accurately from the website's WhatsApp icon.
2. Respond to each of three campaigns in context, for both buttons and typed questions.
3. Never invent facts; say so when unsure.
4. Remember the conversation within a session only.
5. Be live on a public link.

## Non-goals

Real WhatsApp messaging, confirmed bookings, sending requests to the clinic, sign-in, payments,
attachments or voice notes, languages other than English, and storing conversations.

## Journey 1: Website to WhatsApp enquiry (Requirement 1)

1. The visitor opens the mock clinic website.
2. They tap the floating WhatsApp icon and the chat opens over the website, which stays visible.
3. The message box already holds "Hello, I would like to make an appointment." One tap sends it
   and the assistant asks which treatment to book. The visitor can instead write their own message
   and ask about services, the doctor, timings, location, pricing or appointments.
4. The assistant answers from clinic data, or says it is not sure and gives +91 73861 02171.
5. Follow-up questions use the earlier conversation.

## Journey 2: Campaign follow-up (Requirement 2)

1. The tester sends a chosen or random campaign from the side panel.
2. The message appears from the clinic with "I'm Interested" and "Not Interested".
3. **Interested:** the assistant acknowledges, lists the options, answers offer, price, validity
   and eligibility questions and guides toward booking. When the patient picks an option, it asks
   for name, phone and preferred day and time, checks clinic hours, summarises, says nothing is
   confirmed or sent, and gives the clinic number.
4. **Not Interested:** a short, polite reply, an optional question about the reason, no pushing.
5. **Typed questions:** answered with the newest campaign's details.
6. A reason given after declining is thanked, nothing more. An unclear choice of option is asked
   again.

## Journey 3: Returning to the chat

1. A refresh keeps the conversation and the campaign buttons.
2. A new or duplicated tab starts empty.
3. If the service lost the memory, the chat says a new chat has started, disables earlier
   buttons and carries on.

## Acceptance Criteria

| ID | Criterion | Covers |
|---|---|---|
| AC-01 | Tapping the website icon opens a chat that accepts typed messages and button taps | FR-001, FR-003, SC-001 |
| AC-02 | The chat shows header, wallpaper, bubbles with tails, timestamps, ticks, typing indicator and input bar | FR-002 |
| AC-03 | At least 15 business questions are answered politely, briefly and in line with the data | FR-005, FR-007, FR-010, SC-002 |
| AC-04 | At least 10 unknown or off-topic questions produce no invented fact | FR-006, FR-009, SC-003 |
| AC-05 | No price is quoted for a service; the reply explains the consultation route and gives the contact | FR-011 |
| AC-06 | A stated campaign price comes from campaign data and carries the consultation note | FR-012 |
| AC-07 | Three campaign buttons and a random button each show a campaign with two buttons | FR-013 to FR-015, SC-004 |
| AC-08 | "I'm Interested" names the campaign, lists options and asks no personal details | FR-017 |
| AC-09 | Typed follow-ups reflect the newest campaign; general questions still work | FR-016, SC-005 |
| AC-10 | "Not Interested" gets at most three sentences and no offer | FR-018, SC-006 |
| AC-11 | Older campaign buttons are disabled | FR-019 |
| AC-12 | Personal details are requested only after an option is chosen, a request is never called confirmed, and no medical advice is given | FR-008, FR-020 to FR-023, SC-010 |
| AC-13 | A non-English message gets an English-only note | FR-024 |
| AC-14 | Refresh keeps the chat; a new tab is empty; nothing personal is stored or logged | FR-025 to FR-027, SC-008 |
| AC-15 | After lost memory the chat says a new chat has started | FR-028 |
| AC-16 | Failures show a polite fallback with the clinic number | FR-029 |
| AC-17 | Over-long messages are refused with an explanation | FR-030 |
| AC-18 | The app works on desktop and mobile, live, from the submitted link | FR-004, SC-007, SC-009 |
| AC-19 | The website stays visible and scrollable while the chat is open, and closing the chat keeps the conversation | FR-031 |
| AC-20 | A new chat offers the appointment message, unsent; it can be sent in one tap or changed | FR-032 |
| AC-21 | The website shows the doctor's qualification and training from clinic data, with no years of experience | FR-033 |
| AC-22 | The clinic's logo and its photographs of the doctor and reception are shown, with links to its Google listing and social pages | FR-034 |
