# UI Specification

## Screens

| Route | Screen |
|---|---|
| `/` | Mock clinic website with floating WhatsApp icon |
| `/chat` | WhatsApp chat in a phone frame, with the simulation panel |

The icon opens `/chat` in the same tab. Refreshing either route works.

## Mock website

- Header: "Srishti Dental Clinic".
- Hero: "Transforming Your Smile, Transforming Your Life."
- Service categories, opening hours, address and phone numbers, taken from clinic data.
- Floating round WhatsApp button, bottom right, 56 px, green `#25D366`, labelled "Chat with us on
  WhatsApp" for screen readers.

## Chat screen layout

- Desktop (768 px and wider): phone frame (about 390 × 780 px, shrinking to fit) with the
  simulation panel beside it.
- Mobile: chat fills the screen; a "Campaigns" bar above it opens the panel, which closes after
  a campaign is chosen. Input text is 16 px so phones do not zoom.

## Components

| Component | Content and behaviour |
|---|---|
| `SimulationPanel` | Three campaign buttons and "Random campaign"; disabled while sending; shows "Loading campaigns…", or an error with "Try again" |
| `PhoneFrame` | Frame around the chat on desktop |
| `ChatHeader` | Back arrow to website, round avatar, clinic name, "Business account" or "typing…", decorative call and menu icons |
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

- Enter sends. Empty messages cannot be sent. A counter appears after 900 characters and input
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
