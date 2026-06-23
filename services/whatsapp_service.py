from twilio.rest import Client
from config import Config
from utils.logger import logger, log_whatsapp_event

class WhatsAppService:
    @staticmethod
    def send_message(to_phone: str, body: str) -> bool:
        """
        Send a WhatsApp message using the Twilio API.
        to_phone should be in format '+14155238886' (E.164).
        Will prepend 'whatsapp:' if not already present.
        """
        # Format the phone numbers for Twilio
        to_whatsapp = to_phone if to_phone.startswith("whatsapp:") else f"whatsapp:{to_phone}"
        from_whatsapp = Config.TWILIO_WHATSAPP_FROM
        if not from_whatsapp.startswith("whatsapp:"):
            from_whatsapp = f"whatsapp:{from_whatsapp}"

        # Clean/standardize raw phone number for DB logging
        raw_phone = to_phone.replace("whatsapp:", "")

        # Check if credentials are placeholders or empty
        is_mock = (
            not Config.TWILIO_ACCOUNT_SID or 
            not Config.TWILIO_AUTH_TOKEN or 
            Config.TWILIO_AUTH_TOKEN == "[AuthToken]" or
            "ACb72cd7" in Config.TWILIO_ACCOUNT_SID and Config.TWILIO_AUTH_TOKEN == "[AuthToken]"
        )

        if is_mock:
            logger.warning(f"[MOCK SEND] Twilio not fully configured. Message to {raw_phone}: {body}")
            log_whatsapp_event("outbound", raw_phone, body, "mock_success")
            return True

        try:
            client = Client(Config.TWILIO_ACCOUNT_SID, Config.TWILIO_AUTH_TOKEN)
            message = client.messages.create(
                body=body,
                from_=from_whatsapp,
                to=to_whatsapp
            )
            logger.info(f"Twilio message sent successfully: {message.sid}")
            log_whatsapp_event("outbound", raw_phone, body, "success")
            return True
        except Exception as e:
            logger.error(f"Failed to send Twilio WhatsApp message to {raw_phone}: {e}")
            log_whatsapp_event("outbound", raw_phone, body, f"failed: {str(e)}")
            return False
