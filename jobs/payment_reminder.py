from db.connection import get_db_connection
from services.whatsapp_service import WhatsAppService
from utils.logger import logger

def send_payment_reminders():
    """
    Scan for pending orders and send an outbound payment reminder to the client.
    """
    logger.info("Executing background job: Payment Reminders")
    
    query = """
        SELECT o.id as order_id, o.total_amount, l.name as lead_name, l.phone as lead_phone, p.name as product_name
        FROM orders o
        JOIN leads l ON o.lead_id = l.id
        JOIN products p ON o.product_id = p.id
        WHERE o.status = 'pending'
    """
    
    try:
        with get_db_connection() as conn:
            cursor = conn.execute(query)
            pending_orders = cursor.fetchall()

        if not pending_orders:
            logger.info("No pending orders found for payment reminders.")
            return

        for order in pending_orders:
            phone = order["lead_phone"]
            msg = (
                f"⏰ *Payment Reminder*\n\n"
                f"Hi {order['lead_name']},\n"
                f"This is a reminder to complete payment for your order *#{order['order_id']}* ({order['product_name']}).\n"
                f"Amount: *${order['total_amount']:.2f}*\n\n"
                f"Please wire the amount to complete your order."
            )
            
            WhatsAppService.send_message(phone, msg)
            logger.info(f"Payment reminder sent to {phone} for order #{order['order_id']}.")

    except Exception as e:
        logger.error(f"Failed to run payment reminder job: {e}")

if __name__ == "__main__":
    send_payment_reminders()
