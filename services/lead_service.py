from db.connection import get_db_connection
from services.whatsapp_service import WhatsAppService
from utils.logger import logger

class LeadService:
    @staticmethod
    def get_all_leads() -> list[dict]:
        """Fetch all leads from the database."""
        with get_db_connection() as conn:
            cursor = conn.execute("SELECT * FROM leads ORDER BY id DESC")
            return [dict(row) for row in cursor.fetchall()]

    @staticmethod
    def get_lead_by_id(lead_id: int) -> dict | None:
        """Fetch a single lead by its ID."""
        with get_db_connection() as conn:
            cursor = conn.execute("SELECT * FROM leads WHERE id = ?", (lead_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    @staticmethod
    def get_lead_by_phone(phone: str) -> dict | None:
        """Fetch a single lead by its phone number."""
        with get_db_connection() as conn:
            cursor = conn.execute("SELECT * FROM leads WHERE phone = ?", (phone,))
            row = cursor.fetchone()
            return dict(row) if row else None

    @staticmethod
    def create_or_update_lead(name: str, phone: str, status: str = "new", send_greeting: bool = True) -> dict:
        """
        Create a new lead. If the phone already exists, update its name and status.
        Sends a WhatsApp greeting if send_greeting is True.
        """
        existing = LeadService.get_lead_by_phone(phone)
        
        with get_db_connection() as conn:
            if existing:
                # Update existing lead
                conn.execute(
                    "UPDATE leads SET name = ?, status = ? WHERE phone = ?",
                    (name, status, phone)
                )
                conn.commit()
                logger.info(f"Updated existing lead with phone {phone}")
            else:
                # Insert new lead
                conn.execute(
                    "INSERT INTO leads (name, phone, status) VALUES (?, ?, ?)",
                    (name, phone, status)
                )
                conn.commit()
                logger.info(f"Created new lead with phone {phone}")

        # Fetch the final lead state to return
        updated_lead = LeadService.get_lead_by_phone(phone)
        
        if send_greeting:
            greeting_msg = (
                f"Hello {name}! Welcome to our AI Sales Automation System.\n\n"
                "Reply with one of the following numbers or keywords:\n"
                "1️⃣ - View Product Catalog\n"
                "track - Track Order Status"
            )
            WhatsAppService.send_message(phone, greeting_msg)

        return updated_lead

    @staticmethod
    def update_lead_status(lead_id: int, status: str) -> bool:
        """Update the status of a lead."""
        with get_db_connection() as conn:
            cursor = conn.execute(
                "UPDATE leads SET status = ? WHERE id = ?",
                (status, lead_id)
            )
            conn.commit()
            return cursor.rowcount > 0
