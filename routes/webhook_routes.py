from flask import Blueprint, request, Response
from services.chatbot_service import ChatbotService
from utils.logger import log_whatsapp_event

webhook_bp = Blueprint("webhook", __name__)

@webhook_bp.route("/whatsapp-webhook", methods=["POST"])
def whatsapp_webhook():
    """
    POST /whatsapp-webhook
    Twilio webhook endpoint for incoming WhatsApp messages.
    Parses form parameters 'From' (e.g. whatsapp:+14155238886) and 'Body'.
    """
    # Twilio sends URL-encoded form data
    from_number = request.values.get("From", "").strip()
    message_body = request.values.get("Body", "").strip()

    # Clean the prefix for internal storage / logic
    phone = from_number.replace("whatsapp:", "")

    # Audit log inbound message
    log_whatsapp_event("inbound", phone, message_body, "success")

    # Get response from chatbot
    reply_body = ChatbotService.handle_message(phone, message_body)

    # Wrap inside Twilio's standard XML markup (TwiML)
    twiml_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Message>{reply_body}</Message>
</Response>"""

    return Response(twiml_content, mimetype="text/xml")
