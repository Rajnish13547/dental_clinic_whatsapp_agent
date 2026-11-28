# Data Model: Srishti Dental WhatsApp Agent

## Data files (read-only, version controlled, in `backend/data/`)

| File | Source | Contents |
|---|---|---|
| `clinic.json` | Knowledge base PDF | business, contact, hours, doctor, services, appointment process, payment and insurance, FAQs, known gaps |
| `sample_prices.json` | Invented | `sample: true`, currency, price ranges per service |
| `campaigns.json` | Invented | `sample: true`, three campaigns |

Validation at start-up: required keys present, `sample: true` on invented files, every price and
campaign option refers to a known service, campaign dates are valid and the camp day is not a
Monday. The service stops with a clear error if a check fails.

Payment is recorded as "flexible payment options and financing plans (for example implants,
whitening and Invisalign)". Insurance, email and parking are recorded as not published.

## Session state (in memory, one per session id)

| Field | Type | Rules |
|---|---|---|
| `messages` | list of messages | appended each turn; last 40 are sent to the model |
| `active_campaign_id` | string or empty | newest campaign sent |
| `active_campaign_message_id` | string or empty | only this message's buttons are accepted |
| `campaign_responses` | map of campaign to `interested` / `not_interested` | latest tap wins |
| `reason_asked` | set of campaign ids | the reason for declining is asked at most once |
| `booking` | booking request | see below |

At most 500 sessions are held; the oldest is removed first.

## Booking request

| Field | Rules |
|---|---|
| `option` | a service or campaign option the patient chose |
| `name` | 1 to 60 characters |
| `phone` | 10-digit Indian mobile starting 6 to 9, optional `+91` |
| `preferred_date` | today or later in India time; not a Monday |
| `preferred_time` | Tuesday to Saturday 09:00 to 20:00; Sunday 11:00 to 17:00 |
| `stage` | `none`, `collecting`, `summarised`, `declined` |

For the check-up camp the date is fixed and the patient picks one of its time windows.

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

## Proposed sample data (owner to review)

All figures are invented for testing. Amounts are in rupees. Each campaign also has a message
text; a message that shows a price ends with the sample price label.

| Service | Range |
|---|---|
| Consultation | 300 to 500 |
| Teeth cleaning | 1,000 to 2,000 |
| Root canal treatment, per tooth | 4,000 to 8,000 |
| Single-sitting root canal, per tooth | 5,000 to 9,000 |
| Wisdom tooth removal, per tooth | 3,000 to 10,000 |
| Bleeding gum treatment | 2,500 to 6,000 |
| Teeth whitening, in-office | 8,000 to 15,000 |
| Teeth whitening, take-home kit | 5,000 to 9,000 |
| Braces, full course | 30,000 to 70,000 |
| Invisalign / clear aligners | 90,000 to 250,000 |
| Veneers, per tooth | 8,000 to 18,000 |
| Dental implant with crown, per tooth | 25,000 to 50,000 |
| Crown, per tooth | 5,000 to 15,000 |
| Dentures | 15,000 to 40,000 |
| Fluoride application | 1,000 to 2,000 |
| Dental sealant, per tooth | 800 to 1,500 |

TMJ treatment, digital smile designing, smile makeover, full mouth rehabilitation, bad breath
treatment and emergency care have no stored price, so the assistant says it is not sure.

### Campaign `checkup-camp`: Free Dental Check-up Camp

- Date: Sunday, 17 January 2027, 11:00 AM to 5:00 PM
- Location: Srishti Dental Clinic, Madhapur (full address from clinic data)
- Included: dental check-up, oral hygiene guidance, treatment advice
- Slots: 40 in total, in windows 11 AM to 1 PM, 1 PM to 3 PM and 3 PM to 5 PM (the options)
- Price: free. Eligibility: adults and children, one slot per person

### Campaign `whitening-offer`: Teeth Whitening Festive Offer

- Discount: 25%
- Options and prices: in-office 9,000 (regular 12,000); take-home kit 5,250 (regular 7,000)
- Valid until 31 January 2027
- Eligibility: patients found suitable at consultation
- Terms: consultation required first; one offer per patient; cannot be combined with other offers

### Campaign `braces-aligners`: Braces and Aligners Consultation

- Free consultation with Dr. A. Manasa
- Options: braces consultation; Invisalign / clear aligners consultation
- EMI: 6 or 12 month no-cost EMI on treatment plans of 30,000 or more
- Valid until 31 January 2027. Eligibility: teenagers and adults

After a campaign's end date the assistant says it has ended.
