# Design: clinic website

Direction: calm editorial. Established, personal and easy to read. It applies to the website only;
the chat follows the WhatsApp rules in [specs/ui-spec.md](specs/ui-spec.md).

The direction was chosen from principles, not from a study of real example sites.

## Color

| Token | Value | Role |
|---|---|---|
| `--ink` | `#1E2B2A` | body text |
| `--ink-muted` | `#4F615F` | secondary text and labels |
| `--primary` | `#0F4C47` | headings, links, the wordmark |
| `--surface` | `#FAF8F4` | page background |
| `--raised` | `#FFFFFF` | header and panels |
| `--tint` | `#E6F0EC` | hero background |
| `--line` | `#DDD8CD` | dividers and borders |
| `--accent` | `#A84F2A` | short rules and labels, used sparingly |
| `--whatsapp` | `#25D366` | the floating WhatsApp button only |

Text has a contrast of at least 4.5 to 1. There is no dark mode.

## Typography

| Use | Family | Size / line height | Weight |
|---|---|---|---|
| Hero title | Fraunces | 34 to 52 px / 1.12 | 500 |
| Section title | Fraunces | 28 to 32 px / 1.2 | 500 |
| Group title, wordmark | Fraunces | 20 px / 1.3 | 600 |
| Lead text | Source Sans 3 | 19 px / 1.6 | 400 |
| Body | Source Sans 3 | 17 px / 1.6 | 400 |
| Label | Source Sans 3 | 13 px / 1.4, spaced capitals | 600 |

Fonts are hosted with the site. Lines stay under about 65 characters.

## Spacing

A scale of 4, 8, 12, 16, 24, 32, 48 and 72 px. Sections are separated by 72 px (48 px on phones).
Content is at most 1040 px wide, with 24 px side padding (20 px on phones).

## Shape and depth

Corner radius 4 px for panels, none for dividers, round for the WhatsApp button. One soft shadow,
used by the floating button and the chat window. Structure comes from thin lines and space.

## Components

- **Header:** clinic logo mark and wordmark on white with a bottom line; a call link at the right.
- **Hero:** tinted band, short accent rule, title, one lead paragraph, two buttons and a line of
  practical facts, left aligned, with the reception photograph at the right.
- **Buttons:** 48 px high, 4 px radius. Primary is filled with `--primary`; secondary is outlined.
- **Doctor:** photograph on the left; name, accent qualification line, short background and a
  quotation with an accent left rule on the right, above the qualifications as a ruled white panel
  with icons (two columns from 960 px). One column on phones.
- **Services:** one row per category: icon and title on the left, treatments in two columns on
  the right.
- **Visit:** opening hours as a ruled table beside labelled address and phone blocks.
- **Footer:** `--primary` band with the logo mark, wordmark, address, opening days and social
  links.
- **Links:** primary color, underlined; phone numbers dial when tapped.
- **WhatsApp button:** 56 px circle, bottom right, hidden while the chat is open.

## Imagery and icons

One set of line icons drawn for the site (24 px grid, 1.6 px stroke, current color): beside
service categories, qualifications, contact details and actions. Icons are decorative; text carries the meaning.
No emoji as icons on the website.

Pictures are the clinic's own, from its website: the logo mark (gold, also the chat avatar on
`#0F2E22` and the tab icon), the doctor at their desk (4:5) and the reception (square). Photographs
have a 6 px white mat and a thin line, and are never enlarged much beyond their own size. No stock
pictures, patient pictures or testimonials.
