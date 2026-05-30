from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class EnquiryCreate(BaseModel):
    channel: str = Field(..., description="WhatsApp, email, or call")
    customer_name: str
    message: str

class EnquiryResponse(BaseModel):
    id: str
    message: str = "Enquiry created successfully"

class FollowUpRequest(BaseModel):
    delay_minutes: int
    message_template: Optional[str] = None

class EscalateRequest(BaseModel):
    reason: str

class HistoryEventResponse(BaseModel):
    event_type: str
    details: str
    timestamp: datetime

    class Config:
        from_attributes = True

class EnquiryHistoryResponse(BaseModel):
    id: str
    customer_name: str
    channel: str
    message: str
    status: str
    matched_sop: Optional[str] = None
    suggested_response: Optional[str] = None
    escalation_reason: Optional[str] = None
    created_at: datetime
    history: List[HistoryEventResponse]

    class Config:
        from_attributes = True
