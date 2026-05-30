import logging
from pythonjsonlogger import jsonlogger
from datetime import datetime

def setup_logger():
    logger = logging.getLogger("closira_app")
    logger.setLevel(logging.INFO)
    
    # Avoid adding handlers multiple times
    if not logger.handlers:
        logHandler = logging.StreamHandler()
        # Custom formatter to inject timestamp and level
        formatter = jsonlogger.JsonFormatter(
            '%(timestamp)s %(levelname)s %(name)s %(message)s'
        )
        logHandler.setFormatter(formatter)
        logger.addHandler(logHandler)
        
    return logger

app_logger = setup_logger()

# Helper function to easily log events with extra context
def log_event(event_type: str, message: str, **kwargs):
    extra = {
        "event_type": event_type,
        "timestamp": datetime.utcnow().isoformat(),
        **kwargs
    }
    app_logger.info(message, extra=extra)
