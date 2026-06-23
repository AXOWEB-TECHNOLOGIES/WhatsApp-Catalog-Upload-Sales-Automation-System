import logging
from db.connection import get_db_connection

# Configure standard console logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    handlers=[logging.StreamHandler()]
)

logger = logging.getLogger("whatsapp_sales_api")

def log_whatsapp_event(direction: str, phone: str, message: str, status: str):
    """
    Log WhatsApp interaction event to both console and SQLite database log table.
    
    direction: 'inbound' or 'outbound'
    phone: recipient or sender phone number
    message: contents of the message
    status: 'success' or 'failed'
    """
    logger.info(f"[{direction.upper()}] Phone: {phone} | Message: {message[:50]}... | Status: {status}")
    
    try:
        with get_db_connection() as conn:
            conn.execute(
                "INSERT INTO logs (direction, phone, message, status) VALUES (?, ?, ?, ?)",
                (direction, phone, message, status)
            )
            conn.commit()
    except Exception as e:
        logger.error(f"Failed to save message log to database: {e}")
