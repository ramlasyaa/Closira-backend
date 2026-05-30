from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy import text

from app import models, schemas
from app.database import engine, get_db, Base
from app.background_tasks import process_enquiry_async
from app.logger import log_event

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Closira Enquiry API",
    description="A lightweight backend service simulating Closira's core customer enquiry-handling workflow.",
    version="1.0.0"
)

@app.post("/enquiry", response_model=schemas.EnquiryResponse, status_code=201)
def create_enquiry(
    enquiry_data: schemas.EnquiryCreate, 
    background_tasks: BackgroundTasks, 
    db: Session = Depends(get_db)
):
    """
    Create a new inbound customer enquiry. Returns a job ID immediately.
    """
    db_enquiry = models.Enquiry(
        customer_name=enquiry_data.customer_name,
        channel=enquiry_data.channel,
        message=enquiry_data.message
    )
    db.add(db_enquiry)
    db.commit()
    db.refresh(db_enquiry)

    # Log event
    log_event("enquiry_created", f"Created new enquiry {db_enquiry.id}", enquiry_id=db_enquiry.id)

    # Record history
    db_history = models.HistoryEvent(
        enquiry_id=db_enquiry.id,
        event_type="created",
        details=f"Enquiry received via {enquiry_data.channel}"
    )
    db.add(db_history)
    db.commit()

    # Trigger background processing
    background_tasks.add_task(process_enquiry_async, db_enquiry.id, db)

    return schemas.EnquiryResponse(id=db_enquiry.id)


@app.post("/enquiry/{enquiry_id}/follow-up")
def schedule_follow_up(
    enquiry_id: str, 
    request: schemas.FollowUpRequest, 
    db: Session = Depends(get_db)
):
    """
    Schedule a follow-up for an open enquiry.
    """
    db_enquiry = db.query(models.Enquiry).filter(models.Enquiry.id == enquiry_id).first()
    if not db_enquiry:
        raise HTTPException(status_code=404, detail="Enquiry not found")

    db_enquiry.status = "follow_up_scheduled"
    
    details = f"Follow-up scheduled in {request.delay_minutes} minutes."
    if request.message_template:
        details += f" Template: {request.message_template}"

    db_history = models.HistoryEvent(
        enquiry_id=db_enquiry.id,
        event_type="follow_up_scheduled",
        details=details
    )
    db.add(db_history)
    db.commit()

    log_event("follow_up_scheduled", f"Follow-up scheduled for {enquiry_id}", enquiry_id=enquiry_id)
    return {"status": "success", "message": details}


@app.post("/enquiry/{enquiry_id}/escalate")
def escalate_enquiry(
    enquiry_id: str, 
    request: schemas.EscalateRequest, 
    db: Session = Depends(get_db)
):
    """
    Mark an enquiry as escalated to a human agent.
    """
    db_enquiry = db.query(models.Enquiry).filter(models.Enquiry.id == enquiry_id).first()
    if not db_enquiry:
        raise HTTPException(status_code=404, detail="Enquiry not found")

    db_enquiry.status = "escalated"
    db_enquiry.escalation_reason = request.reason

    db_history = models.HistoryEvent(
        enquiry_id=db_enquiry.id,
        event_type="escalated",
        details=f"Manually escalated: {request.reason}"
    )
    db.add(db_history)
    db.commit()

    log_event("escalation_triggered", f"Enquiry {enquiry_id} escalated manually", enquiry_id=enquiry_id)
    return {"status": "success", "message": "Enquiry escalated successfully"}


@app.get("/enquiry/{enquiry_id}/history", response_model=schemas.EnquiryHistoryResponse)
def get_enquiry_history(enquiry_id: str, db: Session = Depends(get_db)):
    """
    Return the full conversation history and status timeline for a given enquiry.
    """
    db_enquiry = db.query(models.Enquiry).filter(models.Enquiry.id == enquiry_id).first()
    if not db_enquiry:
        raise HTTPException(status_code=404, detail="Enquiry not found")
    return db_enquiry


@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    """
    Return API status and database connectivity as a simple health check.
    """
    try:
        db.execute(text("SELECT 1"))
        db_status = "connected"
    except Exception as e:
        db_status = f"disconnected ({str(e)})"
        
    return {
        "api_status": "healthy",
        "database_status": db_status
    }
