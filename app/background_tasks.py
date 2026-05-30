import time
from sqlalchemy.orm import Session
from app.models import Enquiry, HistoryEvent
from app.logger import log_event

# Hardcoded SOPs using keyword matching
SOP_RULES = [
    {
        "name": "Booking Enquiry",
        "keywords": ["book", "reserve", "appointment", "slot"],
        "response": "Here is the link to book your slot: https://closira.com/book"
    },
    {
        "name": "Pricing Question",
        "keywords": ["price", "cost", "fee", "charge", "how much"],
        "response": "Our pricing starts at $49/mo. Visit our pricing page for more details."
    },
    {
        "name": "Complaint",
        "keywords": ["issue", "broken", "terrible", "angry", "complaint", "refund"],
        "response": "We apologize for the inconvenience. A support agent will contact you shortly."
    },
    {
        "name": "After-hours Enquiry",
        "keywords": ["hours", "open", "close", "time"],
        "response": "We are open Monday to Friday, 9 AM to 5 PM."
    }
]

def process_enquiry_async(enquiry_id: str, db: Session):
    """
    Background task to process the enquiry, match against SOPs, 
    and update status or escalate.
    """
    # Simulate processing delay
    time.sleep(2)
    
    enquiry = db.query(Enquiry).filter(Enquiry.id == enquiry_id).first()
    if not enquiry:
        log_event("task_failed", f"Enquiry {enquiry_id} not found in database.", enquiry_id=enquiry_id)
        return

    message_lower = enquiry.message.lower()
    matched_sop = None
    suggested_response = None

    # Simple keyword matching
    for sop in SOP_RULES:
        if any(keyword in message_lower for keyword in sop["keywords"]):
            matched_sop = sop["name"]
            suggested_response = sop["response"]
            break

    if matched_sop:
        enquiry.status = "resolved"
        enquiry.matched_sop = matched_sop
        enquiry.suggested_response = suggested_response
        
        event = HistoryEvent(
            enquiry_id=enquiry.id,
            event_type="sop_matched",
            details=f"Matched SOP: {matched_sop}"
        )
        db.add(event)
        log_event("sop_matched", f"Matched SOP: {matched_sop} for enquiry {enquiry.id}", enquiry_id=enquiry.id, sop=matched_sop)
    else:
        enquiry.status = "escalated"
        enquiry.escalation_reason = "No matching SOP found"
        
        event = HistoryEvent(
            enquiry_id=enquiry.id,
            event_type="escalated",
            details="Escalated due to no SOP match"
        )
        db.add(event)
        log_event("escalation_triggered", f"Escalated enquiry {enquiry.id} - No matching SOP", enquiry_id=enquiry.id)

    db.commit()
    log_event("task_processed", f"Completed processing for enquiry {enquiry.id}", enquiry_id=enquiry.id)
