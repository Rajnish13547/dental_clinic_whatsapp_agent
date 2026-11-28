# Data Model: Srishti Dental WhatsApp Agent

## Data files (read-only, version controlled, in `backend/data/`)

| File | Source | Contents |
|---|---|---|
| `clinic.json` | Knowledge base PDF | business, contact, hours, doctor, services, appointment process, payment and insurance, FAQs, known gaps |
| `campaigns.json` | Written for this project | three campaigns |

Validation at start-up: required keys present, every campaign option refers to a known service,
campaign dates are valid and the camp day is not a Monday. The service stops with a clear error
if a check fails.

Payment is recorded as "flexible payment options and financing plans (for example implants,
whitening and Invisalign)". Treatment prices, insurance, email and parking are recorded as not published.

## Session state (in memory, one per session id)

| Field | Type | Rules |
|---|---|---|
| `messages` | list of messages | appended each turn; last 40 are sent to the model |
| `active_campaign_id` | string or empty | newest campaign sent |
| `active_campaign_message_id` | string or empty | only this message's buttons are accepted |
| `campaign_responses` | map of campaign to `interested` / `not_interested` | latest tap wins; sending the campaign again clears it |
| `reason_asked` | list of campaign ids | the reason for declining is asked at most once |
| `awaiting_reason` | campaign id or empty | set when the reason is asked; cleared by the next message |
| `booking` | booking request | see below |

At most 500 sessions are held; the least recently used idle session is removed first. Requests
for one session run one at a time.

## Booking request

| Field | Rules |
|---|---|
| `option` | a service or campaign option the patient chose |
| `name` | 1 to 60 characters |
| `phone` | 10-digit Indian mobile starting 6 to 9, optional `+91` |
| `preferred_date` | `YYYY-MM-DD`, today or later in India time; not a Monday |
| `preferred_time` | `HH:MM` from opening up to, not including, closing: Tuesday to Saturday 09:00 to 20:00, Sunday 11:00 to 17:00; later than now if the date is today |
| `stage` | `none`, `collecting`, `summarised`, `declined` |

For the check-up camp the date is fixed and the patient picks one of its time windows, so only
name and phone are asked. Declining clears the name, phone, date and time.

```text
none ──choose option──> collecting ──all fields valid──> summarised
collecting ──patient declines──> declined ──choose option──> collecting
any stage ──new campaign sent or "Not Interested"──> none
summarised ──patient changes a detail──> collecting or summarised
```

## Message

| Field | Rules |
|---|---|
| `id` | unique |
| `sender` | `patient` or `clinic` |
| `type` | `text` or `campaign` |
| `text` | patient text up to 1,000 characters |
| `campaign` | campaign id, campaign message id and two buttons, for campaign messages |
| `created_at` | ISO 8601 time |

The unsent draft is held in the browser's memory only; a new chat starts it with the opening
message. The browser also keeps a tick status for patient messages and marks its own "A new chat has
started" line; neither is sent to the service.

## Campaign data

The clinic does not publish campaigns; these details were written for this project. Amounts are
in rupees. Each campaign also has a message text; a message that shows a price ends with the
consultation note.

### Campaign `checkup-camp`: Free Dental Check-up Camp

- Date: Sunday, 17 January 2027, 11:00 AM to 5:00 PM
- Location: Srishti Dental Clinic, Madhapur (full address from clinic data)
- Included: dental check-up, oral hygiene guidance, treatment advice
- Slots: 40 in total, in windows 11 AM to 1 PM, 1 PM to 3 PM and 3 PM to 5 PM (the options)
- Price: free. Eligibility: adults and children, one slot per person

### Campaign `whitening-offer`: Teeth Whitening Festive Offer

- Discount: 25%
- Options and prices: in-office 9,000 (regular 12,000); take-home whitening kit 5,250 (regular 7,000)
- Valid until 31 January 2027
- Eligibility: patients found suitable at consultation
- Terms: consultation required first; one offer per patient; cannot be combined with other offers

### Campaign `braces-aligners`: Braces and Aligners Consultation

- Free consultation with Dr. A. Manasa
- Options: braces consultation; Invisalign / clear aligners consultation
- EMI: 6 or 12 month no-cost EMI on treatment plans of 30,000 or more
- Valid until 31 January 2027. Eligibility: teenagers and adults

After a campaign's end date the assistant says it has ended.
