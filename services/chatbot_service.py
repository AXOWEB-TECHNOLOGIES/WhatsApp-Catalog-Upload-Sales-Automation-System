import re
from services.lead_service import LeadService
from services.product_service import ProductService
from services.order_service import OrderService
from utils.logger import logger

class ChatbotService:
    @staticmethod
    def handle_message(phone: str, message_body: str) -> str:
        """
        Process incoming WhatsApp message and return the response text.
        """
        body = message_body.strip().lower()
        logger.info(f"Chatbot processing message from {phone}: '{message_body}'")

        # 1. Check Greetings
        greetings = {"hi", "hello", "hey", "start", "menu", "help", "greet"}
        if body in greetings:
            # Ensure lead exists in CRM
            lead = LeadService.get_lead_by_phone(phone)
            if not lead:
                # Create a lead with a placeholder name
                LeadService.create_or_update_lead(
                    name="WhatsApp Customer", 
                    phone=phone, 
                    status="new", 
                    send_greeting=False
                )
                welcome = "Welcome to our WhatsApp Sales System! We've registered you as a new lead.\n\n"
            else:
                welcome = f"Welcome back, {lead['name']}!\n\n"

            return (
                f"{welcome}How can I help you today? Reply with one of these options:\n"
                "1️⃣ - View Product Catalog\n"
                "track - Track your last order status"
            )

        # 2. Check Product Catalog Request
        if body == "1":
            products = ProductService.get_all_products()
            if not products:
                return "Our catalog is currently empty. Please check back later!"
            
            catalog_lines = ["🛒 *Product Catalog:*"]
            for p in products:
                status_str = "" if p["stock"] > 0 else " *(Out of stock)*"
                catalog_lines.append(f"[{p['id']}] *{p['name']}* - ${p['price']:.2f}{status_str}")
            
            catalog_lines.append("\nReply with the product ID (e.g. *2*) to view details and buy.")
            return "\n".join(catalog_lines)

        # 3. Check Order Tracking Request
        if body == "track" or body.startswith("track "):
            match = re.match(r"^track\s+(\d+)$", body)
            if match:
                # Track specific order ID
                order_id = int(match.group(1))
                order = OrderService.get_order_by_id(order_id)
                if not order or order["lead_phone"] != phone:
                    return f"Order #{order_id} not found or doesn't belong to this number."
                return f"📦 *Order Status:*\nOrder #{order['id']} ({order['product_name']}) is current state: *{order['status'].upper()}*."
            else:
                # Track latest order for this phone
                order = OrderService.get_latest_order_by_phone(phone)
                if not order:
                    return "You don't have any orders yet. Reply with '1' to view the catalog."
                return f"📦 *Latest Order Status:*\nOrder #{order['id']} ({order['product_name']}) is currently: *{order['status'].upper()}*."

        # 4. Check Buy Request: "buy <id>"
        buy_match = re.match(r"^buy\s+(\d+)$", body)
        if buy_match:
            product_id = int(buy_match.group(1))
            
            # Fetch product details
            product = ProductService.get_product_by_id(product_id)
            if not product:
                return f"Product with ID {product_id} does not exist in our catalog."

            # Fetch or create lead
            lead = LeadService.get_lead_by_phone(phone)
            if not lead:
                lead = LeadService.create_or_update_lead(
                    name="WhatsApp Customer", 
                    phone=phone, 
                    status="new", 
                    send_greeting=False
                )

            try:
                # Place order
                order = OrderService.create_order(lead["id"], product_id)
                return (
                    f"✅ *Order Created Successfully!*\n\n"
                    f"Order ID: #{order['id']}\n"
                    f"Product: *{order['product_name']}*\n"
                    f"Total Amount: *${order['total_amount']:.2f}*\n"
                    f"Status: *{order['status'].upper()}*\n\n"
                    f"Thank you for your purchase! We will send you payment details shortly."
                )
            except ValueError as e:
                return f"❌ *Failed to place order:* {str(e)}"

        # 5. Check Product Details Request (if message is a standalone integer ID)
        if body.isdigit():
            product_id = int(body)
            product = ProductService.get_product_by_id(product_id)
            if product:
                stock_status = f"In stock: {product['stock']}" if product["stock"] > 0 else "Out of stock"
                return (
                    f"📦 *{product['name']}*\n"
                    f"Price: ${product['price']:.2f}\n"
                    f"Stock: {stock_status}\n\n"
                    f"Description:\n{product['description']}\n\n"
                    f"To purchase this product, reply with: *buy {product['id']}*"
                )
            # If digit does not match any product ID, fall through to default fallback

        # 6. Fallback message (AI Sales Assistant via Groq)
        ai_reply = ChatbotService.get_ai_reply(message_body)
        if ai_reply:
            return f"🤖 *AI Assistant:*\n{ai_reply}"

        return (
            "Sorry, I didn't catch that. 🤖\n\n"
            "Try replying with:\n"
            "• *hi* - See main menu\n"
            "• *1* - View product catalog\n"
            "• *track* - View latest order status"
        )

    @staticmethod
    def get_ai_reply(user_message: str) -> str | None:
        """
        Queries Groq LLM API to generate a smart AI reply for unrecognized user inputs.
        """
        from config import Config
        import requests

        api_key = Config.GROQ_API_KEY
        if not api_key or api_key == "your_auth_token_here" or "gsk_" not in api_key:
            return None

        try:
            products = ProductService.get_all_products()
            catalog_str = "\n".join([
                f"- ID {p['id']}: {p['name']} (${p['price']:.2f}). {p['description']}. Stock: {p['stock']} left."
                for p in products
            ])

            system_instruction = (
                "You are an AI sales assistant for our WhatsApp Catalog. "
                "Keep replies brief (max 2-3 sentences). Be helpful and friendly. "
                "Here is our product catalog:\n"
                f"{catalog_str}\n\n"
                "If they want to buy, tell them to reply with 'buy <product_id>' (e.g. 'buy 2'). "
                "If they want to list catalog, reply '1'. "
                "For status check, reply 'track'."
            )

            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }

            payload = {
                "model": "llama-3.1-8b-instant",
                "messages": [
                    {"role": "system", "content": system_instruction},
                    {"role": "user", "content": user_message}
                ],
                "temperature": 0.7,
                "max_tokens": 150
            }

            response = requests.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers=headers,
                json=payload,
                timeout=5
            )

            if response.status_code == 200:
                res_data = response.json()
                return res_data["choices"][0]["message"]["content"].strip()
            else:
                logger.error(f"Groq API error (status {response.status_code}): {response.text}")
                return None
        except Exception as e:
            logger.error(f"Failed to generate AI response: {e}")
            return None
