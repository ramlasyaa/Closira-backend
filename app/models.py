import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.database import Base

class Enquiry(Base):
    __tablename__ = "enquiries"

    id = Column(String, primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    customer_name = Column(String, index=True)
    channel = Column(String, index=True)
    message = Column(Text)
    status = Column(String, index=True, default="processing")
    matched_sop = Column(String, nullable=True)
    suggested_response = Column(Text, nullable=True)
    escalation_reason = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    history = relationship("HistoryEvent", back_populates="enquiry", cascade="all, delete-orphan")


class HistoryEvent(Base):
    __tablename__ = "history_events"

    id = Column(String, primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    enquiry_id = Column(String, ForeignKey("enquiries.id"))
    event_type = Column(String, index=True)
    details = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)

    enquiry = relationship("Enquiry", back_populates="history")
