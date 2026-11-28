# API Specification

JSON over HTTPS. Only origins in `FRONTEND_ORIGINS` are allowed by CORS. No authentication; the
API key stays on the server.

## Common types

### ChatMessage

```json
{
  "id": "msg_7f3a",
  "sender": "clinic",
  "type": "campaign",
  "text": "Teeth Whitening Festive Offer ...",
  "campaign": {
    "id": "whitening-offer",
    "campaign_message_id": "cm_91be",
    "buttons": [
      {"action": "interested", "label": "I'm Interested"},
      {"action": "not_interested", "label": "Not Interested"}
    ]
  },
  "created_at": "2026-11-28T10:15:00Z"
}
```

| Field | Type | Notes |
|---|---|---|
| `id` | string | unique |
| `sender` | `"clinic"` or `"patient"` | responses contain clinic messages only |
| `type` | `"text"` or `"campaign"` | |
| `text` | string | WhatsApp-style `*bold*` and `_italic_` |
| `campaign` | object or null | set only for campaign messages |
| `created_at` | string | ISO 8601, UTC |

### Session fields (in every POST body)

| Field | Type | Required | Notes |
|---|---|---|---|
| `session_id` | string (UUID) | yes | one per browser tab |
| `expects_history` | boolean | yes | true if the client already holds a conversation |

`session_reset` in a response is true when `expects_history` was true but the server had no memory
of the session. The request is then handled in a new session.

## Endpoints

### GET /health

`200`

```json
{"status": "ok", "model_configured": true}
```

Does not call the model.

### GET /campaigns

`200`

```json
{
  "campaigns": [
    {
      "id": "checkup-camp",
      "name": "Free Dental Check-up Camp",
      "message": "...",
      "buttons": [
        {"action": "interested", "label": "I'm Interested"},
        {"action": "not_interested", "label": "Not Interested"}
      ]
    }
  ]
}
```

Returns exactly three campaigns. The "Random campaign" button picks one of these ids in the
browser and calls the send endpoint.

### POST /campaigns/{id}/send

Adds the campaign to the session and makes it active.

Request

```json
{"session_id": "0b6f6c1e-2f55-4a3a-9a57-0d1f2a7c9e11", "expects_history": false}
```

`200`

```json
{"session_reset": false, "active_campaign_id": "checkup-camp", "message": { "...": "ChatMessage" }}
```

### POST /chat

Text message

```json
{
  "session_id": "0b6f6c1e-2f55-4a3a-9a57-0d1f2a7c9e11",
  "expects_history": true,
  "type": "text",
  "text": "How long is the offer valid?"
}
```

Button tap

```json
{
  "session_id": "0b6f6c1e-2f55-4a3a-9a57-0d1f2a7c9e11",
  "expects_history": true,
  "type": "button",
  "button": {
    "campaign_id": "whitening-offer",
    "campaign_message_id": "cm_91be",
    "action": "interested"
  }
}
```

| Field | Rules |
|---|---|
| `type` | `"text"` or `"button"` |
| `text` | required for text; 1 to 1,000 characters after trimming |
| `button.action` | `"interested"` or `"not_interested"` |
| `button.campaign_message_id` | must be the newest campaign message, unless the session was reset |

`200`

```json
{
  "session_reset": false,
  "active_campaign_id": "whitening-offer",
  "replies": [ { "...": "ChatMessage" } ],
  "fallback": false
}
```

A model failure still returns `200` with the fallback message and `"fallback": true`.

## Errors

```json
{"error": {"code": "stale_button", "message": "This campaign message is no longer active."}}
```

| Status | Code | When |
|---|---|---|
| 404 | `unknown_campaign` | campaign id does not exist |
| 409 | `stale_button` | tap on an older campaign message |
| 422 | `message_too_long` | text over 1,000 characters |
| 422 | `invalid_request` | any other invalid body |
| 500 | `server_error` | unexpected failure; no technical detail returned |

## Behaviour

- Requests for one session are processed one at a time.
- Message text and personal details are never logged.
