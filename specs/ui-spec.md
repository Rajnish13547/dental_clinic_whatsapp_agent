# UI Specification

## Screens

| Route | Screen |
|---|---|
| `/` | Mock clinic website with floating WhatsApp icon |
| `/chat` | The same website with the chat window open over it |

The icon opens `/chat` in the same tab without moving the page. Refreshing either route works.

## Mock website

- Sections: header, hero, doctor, services and visit.
- Header: the clinic's logo mark and "Srishti Dental Clinic", with a call link at the right (icon only on
  phones).
- Hero: "Transforming Your Smile, Transforming Your Life." with one paragraph, a "Book an
  appointment" button that opens the chat, a "Call" link, and the open days and area. A photograph
  of the reception sits at the right (below the text under 960 px).
- Doctor ("Meet your dentist", straight after the hero): the doctor's photograph, name, "BDS ·
  Founder and lead dentist", background, philosophy, and a list of qualifications and training,
  each with an icon. No years of experience (the clinic's sources disagree).
- Services by category, each with an icon.
- Visit: opening hours, address with a "Get directions" map link, and phone numbers (tap to
  call), taken from clinic data.
- Visit also links "Read patient reviews" to the clinic's Google listing, as does "Get
  directions".
- Footer: logo mark, clinic name, address, opening days, and Facebook, Instagram and YouTube
  links.
- Outside links open in a new tab.
- Pictures come from the clinic's own website and are served with this site. They sit in
  `frontend/src/assets/clinic/`.
- Floating round WhatsApp button, bottom right, 56 px, green `#25D366`, labelled "Chat with us on
  WhatsApp" for screen readers; hidden while the chat is open.
- Look and fonts follow [DESIGN.md](../DESIGN.md). Fraunces and Source Sans 3 are served with
  the site through the `@fontsource-variable` packages, so no font service is called.

## Chat window layout

The website stays visible, scrollable and usable behind the chat. Nothing dims it.

- Desktop (768 px and wider): the window floats over the page at the bottom right, 380 px wide
  and up to 800 px tall. The campaign panel sits above the phone frame as a compact two-column
  card.
- Screens lower than 640 px: the panel is behind a "Campaigns" bar.
- Mobile (under 768 px): the window covers the lower 68% of the screen, with the website above
  it. The page gets extra space at the bottom so all of it can be scrolled into view. A
  "Campaigns" bar opens the panel, which closes after a campaign is chosen. Input text is 16 px
  so phones do not zoom.
- The back arrow ("Close chat") or the Escape key closes the window and returns focus to the
  button that opened it. The conversation is kept.

## Components

| Component | Content and behaviour |
|---|---|
| `ChatWindow` | The floating window holding the panel and the phone |
| `SimulationPanel` | Three campaign buttons and "Random campaign"; disabled while sending; shows "Loading campaigns…", or an error with "Try again" |
| `PhoneFrame` | Frame around the chat; plain on mobile |
| `ChatHeader` | Back arrow that closes the chat, round avatar with the logo mark, clinic name, "Business account" or "typing…", decorative call and menu icons |
| `MessageList` | Wallpaper, date chip, the note "Ask Srishti Dental Clinic about services, timings or booking.", scrolls to the newest message |
| `MessageBubble` | Incoming or outgoing, tail on the first of a group, time; ticks on outgoing |
| `ReplyButtons` | Two full-width buttons under a campaign message |
| `TypingIndicator` | Incoming bubble with three animated dots |
| `SystemNotice` | Centred chip: "A new chat has started" |
| `InputBar` | Emoji, attach and camera icons (decorative), "Message" field, round button showing a microphone when empty and send when typing |

## WhatsApp styling rules

| Element | Value |
|---|---|
| Header background | `#008069`, white text |
| Chat background | `#EFEAE2` with a faint doodle pattern drawn for this project |
| Outgoing bubble | `#D9FDD3`, right aligned, top-right tail |
| Incoming bubble | `#FFFFFF`, left aligned, top-left tail |
| Bubble shape | radius 7.5 px, shadow `0 1px 0.5px rgba(11,20,26,.13)`, maximum width 80% |
| Message text | 14.2 px, `#111B21`, system font stack |
| Time | 11 px, `#667781` (`#57676f` on outgoing bubbles), bottom right inside the bubble |
| Ticks | one grey while sending, two grey when delivered, two blue `#53BDEB` when a reply arrives |
| Reply buttons | white, `#008069` text, divider above, centred; disabled ones grey |
| Input bar | background `#F0F2F5`, white rounded field, round button `#00A884` |
| Date chip | white, rounded, small grey text |

Text shows `*bold*`, `_italic_` and line breaks. Content is never inserted as raw HTML.

## Behaviour

- A new chat holds "Hello, I would like to make an appointment." in the message box with the
  cursor at its end, unsent. The patient's changes are kept if the chat is closed and reopened.
  If a campaign arrives while the text is unchanged, the box is cleared. A chat that already has
  messages starts with an empty box.
- The message box grows with the text, up to four lines, so the opening message is shown in full.
- Enter sends and Shift+Enter starts a new line. Empty messages cannot be sent. A counter appears after 900 characters and input
  stops at 1,000.
- The patient's bubble appears at once; the typing indicator shows until the reply arrives.
- Tapping a reply button adds the button label as the patient's bubble.
- When a new campaign arrives, buttons on older campaign messages are disabled. All reply buttons
  are also disabled while a request is in progress.
- The website pings `/health` on load to wake the backend. If a reply takes over 5 seconds, a
  "Connecting to the clinic…" line appears. Requests time out after 75 seconds.
- A failed request shows the fallback message with the clinic number.
- `session_reset` adds the system notice before the reply and disables earlier buttons.
- Session id and messages are kept in tab storage; a duplicated tab starts empty.
- After a refresh the same messages and buttons are shown. A message that was still being sent
  shows two grey ticks, and a reply that had not arrived is not shown.

## Accessibility

Buttons and icons have accessible names, focus is visible, the message list announces new
messages, and text has a contrast of at least 4.5 to 1 (disabled buttons excepted).
