"""Fixed replies from specs/agent-spec.md."""

CLINIC_PHONE = "+91 73861 02171"

# The chat offers this text, unsent, in every new chat.
OPENING_MESSAGE = "Hello, I would like to make an appointment."

PRICE_LABEL = "_The final cost is confirmed after consultation._"

TEMPLATES: dict[str, str] = {
    "interested": (
        "Thank you for your interest in *{campaign}*! Here are the options:\n{options}\n"
        "Reply with the one you would like, or ask me anything about it."
    ),
    "not_interested": (
        "No problem, thank you for letting us know. If you like, you can tell us why. "
        "We are here whenever you need us."
    ),
    "not_interested_again": (
        "No problem, thank you for letting us know. We are here whenever you need us."
    ),
    "ask_details": (
        "Great choice: *{option}*. To note your request, please share {missing}. "
        f"You may skip this and contact us directly on {CLINIC_PHONE}."
    ),
    "ask_missing": (
        "Thank you. To finish noting your request, please also share {missing}. "
        f"You may skip this and contact us directly on {CLINIC_PHONE}."
    ),
    "ask_option": "Sure. Which would you like to book?\n{options}",
    "ask_service": "Sure. Which treatment or service would you like to book?",
    "welcome_booking": (
        "Hello! Thank you for contacting Srishti Dental Clinic. Which treatment or service would "
        "you like to book? If you are not sure, reply *consultation*."
    ),
    "campaign_ended": (
        "Thank you for your interest. *{campaign}* has ended. Please contact the clinic on "
        f"{CLINIC_PHONE} about current offers."
    ),
    "reason_thanks": "Thank you for telling us. We are here whenever you need us.",
    "closed_time": "Sorry, the clinic is closed then ({reason}). Please suggest another day and time.",
    "invalid_phone": "That phone number does not look complete. Please send a 10-digit mobile number.",
    "summary": (
        "Here is your request:\n{summary}\n"
        "This is *not confirmed* and has not been sent to the clinic. "
        f"Please call or WhatsApp {CLINIC_PHONE} to confirm."
    ),
    "declined_details": f"That is fine. To book, call or WhatsApp {CLINIC_PHONE}.",
    "emergency": (
        "Please stay calm and call the clinic now on 73861 02171. If it is Monday or after hours, "
        "I am not sure what applies, so please still contact the clinic."
    ),
    "medical_advice": (
        "I cannot diagnose or advise on treatment here. Dr. A. Manasa can examine you; "
        f"to book a consultation, call or WhatsApp {CLINIC_PHONE}."
    ),
    "off_topic": (
        "I can only help with Srishti Dental Clinic, such as services, timings, location and "
        "appointments. How can I help?"
    ),
    "non_english": "Sorry, I can only chat in English at the moment.",
    "not_sure": f"I am not sure about that. Please contact the clinic on {CLINIC_PHONE}.",
    "fallback": (
        "Sorry, I could not reply just now. Please try again, or contact the clinic on "
        f"{CLINIC_PHONE}."
    ),
}
