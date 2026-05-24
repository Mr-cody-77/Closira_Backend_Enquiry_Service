def classify_sop(enquiry):
    """
    Classify the SOP based on the enquiry keywords matching.
    """
    PRICE_KEYWORDS = [
        "price", "pricing", "cost", "fee", "charge",
        "charges", "plan", "plans", "subscription",
        "quote", "quotation", "package"
    ]

    COMPLAINT_KEYWORDS = [
        "complaint", "issue", "problem", "bad",
        "poor", "refund", "delay", "broken",
        "error", "failed", "failure", "not working", "complain", "disappointed", "unsatisfied"
    ]

    BOOKING_KEYWORDS = [
        "book", "booking", "appointment",
        "schedule", "reserve", "reservation",
        "demo", "meeting", "call", "consultation"
    ]

    message = enquiry.lower()

    if any(keyword in message for keyword in PRICE_KEYWORDS):
        return "pricing enquiry"

    if any(keyword in message for keyword in COMPLAINT_KEYWORDS):
        return "complaint"

    if any(keyword in message for keyword in BOOKING_KEYWORDS):
        return "booking enquiry"

    return None