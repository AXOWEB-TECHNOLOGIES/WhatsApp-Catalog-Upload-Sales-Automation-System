from db.connection import get_db_connection
from services.whatsapp_service import WhatsAppService
from config import Config
from utils.logger import logger

def generate_daily_report():
    """
    Query today's business metrics and dispatch a compiled report to the configured admin phone.
    """
    logger.info("Executing background job: Daily Performance Report")
    
    admin_phone = Config.ADMIN_PHONE
    if not admin_phone:
        logger.warning("ADMIN_PHONE not set in configurations. Report will only be logged locally.")

    try:
        with get_db_connection() as conn:
            # Leads created today (in UTC/local server time boundary)
            leads_cursor = conn.execute(
                "SELECT COUNT(*) FROM leads WHERE created_at >= date('now', 'start of day')"
            )
            leads_today = leads_cursor.fetchone()[0]

            # Orders and revenue created today
            orders_cursor = conn.execute(
                "SELECT COUNT(*), SUM(total_amount) FROM orders WHERE created_at >= date('now', 'start of day')"
            )
            orders_row = orders_cursor.fetchone()
            orders_today = orders_row[0] or 0
            revenue_today = orders_row[1] or 0.0

            # Conversion metrics
            total_leads_cursor = conn.execute("SELECT COUNT(*) FROM leads")
            total_leads = total_leads_cursor.fetchone()[0] or 0

            converted_leads_cursor = conn.execute("SELECT COUNT(*) FROM leads WHERE status = 'converted'")
            converted_leads = converted_leads_cursor.fetchone()[0] or 0

        # Construct the performance summary message
        report_text = (
            f"📊 *Daily Sales Performance Report*\n\n"
            f"📈 *Today's Performance Metrics:*\n"
            f"• New Leads Onboarded: {leads_today}\n"
            f"• Orders Finalized: {orders_today}\n"
            f"• Total Revenue: ${revenue_today:.2f}\n\n"
            f"👥 *Overall Funnel Stats:*\n"
            f"• Total CRM Leads: {total_leads}\n"
            f"• Converted Customers: {converted_leads}\n"
            f"• Funnel Conversion Rate: {((converted_leads / total_leads * 100) if total_leads > 0 else 0.0):.1f}%\n\n"
            f"Report generated automatically."
        )

        logger.info(f"Daily report generated:\n{report_text}")

        if admin_phone:
            WhatsAppService.send_message(admin_phone, report_text)
            logger.info(f"Daily report dispatched via WhatsApp to {admin_phone}")

    except Exception as e:
        logger.error(f"Failed to generate daily performance report: {e}")

if __name__ == "__main__":
    generate_daily_report()
