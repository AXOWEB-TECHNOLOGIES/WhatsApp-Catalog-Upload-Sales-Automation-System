# 📒 Notion Playbook: WhatsApp AI Sales Automation System

Welcome to the ultimate playbook for building a WhatsApp sales automation backend from scratch! This backend is designed as a code-first, production-grade system using Python, Flask, SQLite, and the Twilio WhatsApp API. 

No complex low-code/no-code platforms like n8n or Make, and no frontend overhead — **WhatsApp itself is the user interface**.

---

## 🎯 1. Project Overview & Architecture

This system automates the sales journey for customers browsing products, getting info, placing orders, and receiving payment reminders. 

```
                                  +-------------------+
                                  |   WhatsApp App    |
                                  +---------+---------+
                                            |
                                            | (Twilio Webhook)
                                            v
                                  +---------+---------+
                                  |    ngrok / HTTPS  |
                                  +---------+---------+
                                            |
                                            v
+-------------------------------------------+-------------------------------------------+
| FLASK API BACKEND                                                                     |
|                                                                                       |
|  +------------------+     +-----------------------+     +--------------------------+  |
|  |   API Controllers| --> |     Service Layer     | --> |   Data Access Layer      |  |
|  |   (Blueprints)   |     |   (Business Logic)    |     |   (db/connection.py)     |  |
|  +------------------+     +-----------------------+     +--------------------------+  |
|         ^                             ^                              |                |
|         | (HTTP)                      | (Twilio SDK)                 v                |
|         v                             v                       +------+------+         |
|  +--------------+            +-----------------+              |  SQLite DB  |         |
|  | Admin Clients|            |  Twilio Sandbox |              | (database.db|         |
|  +--------------+            +-----------------+              +-------------+         |
|                                                                                       |
|  +---------------------------------------------------------------------------------+  |
|  | APScheduler Background Tasks (Daily Reports, Payment Reminders)                 |  |
|  +---------------------------------------------------------------------------------+  |
+---------------------------------------------------------------------------------------+
```

---

## 📦 2. Folder Structure

Here is the folder structure we are building:

```
whatsapp-catalogue/
├── .env
├── .gitignore
├── requirements.txt
├── config.py
├── app.py
├── schema.sql
├── db/
│   ├── connection.py
│   └── database.db (gitignored SQLite DB file)
├── routes/
│   ├── lead_routes.py
│   ├── product_routes.py
│   ├── order_routes.py
│   └── webhook_routes.py
├── services/
│   ├── lead_service.py
│   ├── product_service.py
│   ├── order_service.py
│   ├── chatbot_service.py
│   └── whatsapp_service.py
├── jobs/
│   ├── payment_reminder.py
│   └── daily_report.py
└── utils/
    ├── validators.py
    └── logger.py
```

---

## 🔑 3. Twilio Setup & Sandbox Activation

1. **Sign Up**: Register for a free trial at [twilio.com](https://www.twilio.com).
2. **Activate Sandbox**: Go to **Console -> Messaging -> Try it out -> Send a WhatsApp message**.
3. **Connect Your Phone**: Message `join <sandbox-code>` (e.g., `join sandbox-word`) from your personal WhatsApp account to the Sandbox number (typically `+1 415 523 8886`).
4. **Copy API Keys**: Retrieve your `Account SID` and `Auth Token` from your Twilio Console dashboard and configure them in `.env`.

---

## 🛠️ 4. Build Phase - Step-by-Step Implementation

### Step 4.1: Project Setup & Environment
Create a virtual environment, activate it, and install required libraries:

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Install libraries
pip install Flask==3.0.3 twilio==9.1.0 python-dotenv==1.0.1 APScheduler==3.10.4 gunicorn==22.0.0 requests==2.32.3
```

#### `.env` File configuration
Save the following configurations inside the `.env` file:
```env
TWILIO_ACCOUNT_SID=your_twilio_account_sid_here
TWILIO_AUTH_TOKEN=your_auth_token_here
TWILIO_WHATSAPP_FROM=whatsapp:+14155238886
DATABASE_PATH=db/database.db
FLASK_SECRET_KEY=supersecretdevelopmentkey
ADMIN_PHONE=+919876543210
```

#### `config.py` Configuration Loader
```python
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(dotenv_path=BASE_DIR / ".env")

class Config:
    SECRET_KEY = os.environ.get("FLASK_SECRET_KEY", "dev_secret_key")
    DATABASE_PATH = os.environ.get("DATABASE_PATH", "db/database.db")
    TWILIO_ACCOUNT_SID = os.environ.get("TWILIO_ACCOUNT_SID")
    TWILIO_AUTH_TOKEN = os.environ.get("TWILIO_AUTH_TOKEN")
    TWILIO_WHATSAPP_FROM = os.environ.get("TWILIO_WHATSAPP_FROM", "whatsapp:+14155238886")
    ADMIN_PHONE = os.environ.get("ADMIN_PHONE")
```

---

### Step 4.2: Database Schema & connection pool

#### `schema.sql` (Tables & Initial Seed)
```sql
DROP TABLE IF EXISTS logs;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS leads;

CREATE TABLE leads (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    phone TEXT UNIQUE NOT NULL,
    status TEXT DEFAULT 'new',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT,
    price REAL NOT NULL,
    stock INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    lead_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    status TEXT DEFAULT 'pending',
    total_amount REAL NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (lead_id) REFERENCES leads (id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products (id) ON DELETE RESTRICT
);

CREATE TABLE logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    direction TEXT NOT NULL, -- inbound / outbound
    phone TEXT NOT NULL,
    message TEXT,
    status TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO products (name, description, price, stock) VALUES
('Wireless Headphones', 'Premium noise-canceling over-ear wireless headphones.', 50.00, 10),
('Mechanical Keyboard', 'RGB backlit mechanical keyboard with tactile blue switches.', 80.00, 5),
('Smart Watch', 'Elegant smartwatch with fitness tracking and heart rate monitoring.', 120.00, 3);
```

#### `db/connection.py` Connection Pooling & Migrations
```python
import sys
import sqlite3
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import Config

def get_db_connection():
    db_path = Path(Config.DATABASE_PATH)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def init_db():
    schema_path = Path(__file__).resolve().parent.parent / "schema.sql"
    with get_db_connection() as conn:
        with open(schema_path, "r", encoding="utf-8") as f:
            conn.executescript(f.read())
        conn.commit()
    print("Database initialized successfully.")
```

---

### Step 4.3: Services Layer (Lead, Product, Order, Twilio)

#### `services/whatsapp_service.py` (Twilio Sender API Wrapper)
```python
from twilio.rest import Client
from config import Config
from utils.logger import log_whatsapp_event

class WhatsAppService:
    @staticmethod
    def send_message(to_phone: str, body: str) -> bool:
        to_whatsapp = to_phone if to_phone.startswith("whatsapp:") else f"whatsapp:{to_phone}"
        from_whatsapp = Config.TWILIO_WHATSAPP_FROM
        
        # Checking mock status if credentials are missing
        if not Config.TWILIO_ACCOUNT_SID or not Config.TWILIO_AUTH_TOKEN or Config.TWILIO_AUTH_TOKEN == "[AuthToken]":
            print(f"[MOCK WhatsApp Message] Sent to {to_phone}: {body}")
            log_whatsapp_event("outbound", to_phone, body, "mock_success")
            return True

        try:
            client = Client(Config.TWILIO_ACCOUNT_SID, Config.TWILIO_AUTH_TOKEN)
            client.messages.create(body=body, from_=from_whatsapp, to=to_whatsapp)
            log_whatsapp_event("outbound", to_phone, body, "success")
            return True
        except Exception as e:
            log_whatsapp_event("outbound", to_phone, body, f"failed: {str(e)}")
            return False
```

#### `services/lead_service.py` (Lead CRM CRUD)
Updates existing phone numbers instead of throwing SQL unique constraint violations:
```python
from db.connection import get_db_connection
from services.whatsapp_service import WhatsAppService

class LeadService:
    @staticmethod
    def create_or_update_lead(name: str, phone: str, status: str = "new", send_greeting: bool = True) -> dict:
        # Check if already present
        with get_db_connection() as conn:
            row = conn.execute("SELECT * FROM leads WHERE phone = ?", (phone,)).fetchone()
            if row:
                conn.execute("UPDATE leads SET name = ?, status = ? WHERE phone = ?", (name, status, phone))
            else:
                conn.execute("INSERT INTO leads (name, phone, status) VALUES (?, ?, ?)", (name, phone, status))
            conn.commit()
        
        if send_greeting:
            msg = f"Hello {name}! Welcome to AI Sales.\n\nReply:\n1️⃣ - Products Catalog\ntrack - Track Order"
            WhatsAppService.send_message(phone, msg)
            
        with get_db_connection() as conn:
            res = conn.execute("SELECT * FROM leads WHERE phone = ?", (phone,)).fetchone()
            return dict(res)
```

#### `services/chatbot_service.py` (Rule Engine & State Processing)
Processes text commands matching `hi`, `1`, product ID (e.g. `2`), `buy <id>`, `track <id>`:
```python
import re
from services.lead_service import LeadService
from services.product_service import ProductService
from services.order_service import OrderService

class ChatbotService:
    @staticmethod
    def handle_message(phone: str, message_body: str) -> str:
        body = message_body.strip().lower()

        # Welcome
        if body in {"hi", "hello", "hey", "start", "menu"}:
            LeadService.create_or_update_lead("WhatsApp Customer", phone, "new", send_greeting=False)
            return "Welcome to our WhatsApp Store! 🏪\n\nOptions:\n• Reply *1* - View Catalog\n• Reply *track* - View Order Status"

        # Catalog
        if body == "1":
            products = ProductService.get_all_products()
            lines = ["🛒 *Available Products:*"]
            for p in products:
                lines.append(f"[{p['id']}] *{p['name']}* - ${p['price']:.2f}")
            lines.append("\nSend the product number to see details.")
            return "\n".join(lines)

        # Order Tracking
        if body == "track" or body.startswith("track "):
            order = OrderService.get_latest_order_by_phone(phone)
            if not order:
                return "No orders found. Type '1' to view products!"
            return f"📦 Order #{order['id']} ({order['product_name']}) is: *{order['status'].upper()}*"

        # Buy flow
        buy_match = re.match(r"^buy\s+(\d+)$", body)
        if buy_match:
            pid = int(buy_match.group(1))
            lead = LeadService.create_or_update_lead("WhatsApp Customer", phone, "new", send_greeting=False)
            try:
                order = OrderService.create_order(lead["id"], pid)
                return f"✅ Order Placed! ID: #{order['id']}. Total: ${order['total_amount']:.2f}."
            except ValueError as e:
                return f"❌ Error: {str(e)}"

        # Product details
        if body.isdigit():
            p = ProductService.get_product_by_id(int(body))
            if p:
                return f"📦 *{p['name']}*\nPrice: ${p['price']:.2f}\nStock: {p['stock']}\n\n{p['description']}\n\nReply *buy {p['id']}* to order."

        # Fallback message (AI Sales Assistant via Groq)
        ai_reply = ChatbotService.get_ai_reply(message_body)
        if ai_reply:
            return f"🤖 *AI Assistant:*\n{ai_reply}"

        return "Oops! I didn't get that. Send *hi* for the main menu."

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
            return None
        except Exception as e:
            return None
```

---

### Step 4.4: Flask Controller blueprints

#### `routes/webhook_routes.py` (Twilio Callback Receiver)
```python
from flask import Blueprint, request, Response
from services.chatbot_service import ChatbotService
from utils.logger import log_whatsapp_event

webhook_bp = Blueprint("webhook", __name__)

@webhook_bp.route("/whatsapp-webhook", methods=["POST"])
def whatsapp_webhook():
    from_num = request.values.get("From", "").strip()
    msg_body = request.values.get("Body", "").strip()
    phone = from_num.replace("whatsapp:", "")
    
    log_whatsapp_event("inbound", phone, msg_body, "success")
    reply = ChatbotService.handle_message(phone, msg_body)
    
    twiml = f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Message>{reply}</Message>
</Response>"""
    return Response(twiml, mimetype="text/xml")
```

---

### Step 4.5: Scheduled Background Jobs (APScheduler)

#### `jobs/payment_reminder.py` (Follow-ups)
```python
from db.connection import get_db_connection
from services.whatsapp_service import WhatsAppService

def send_payment_reminders():
    query = """
        SELECT o.id, o.total_amount, l.name, l.phone, p.name as prod_name
        FROM orders o JOIN leads l ON o.lead_id = l.id JOIN products p ON o.product_id = p.id
        WHERE o.status = 'pending'
    """
    with get_db_connection() as conn:
        orders = conn.execute(query).fetchall()
        for o in orders:
            msg = f"⏰ Hi {o['name']}, pending payment for Order #{o['id']} ({o['prod_name']}) of ${o['total_amount']:.2f}."
            WhatsAppService.send_message(o['phone'], msg)
```

---

## 🧪 5. Testing with Postman & ngrok

### Webhook Tunneling via ngrok
To expose your localhost to Twilio:
```bash
# Expose port 5000
ngrok http 5000
```
Copy the Forwarding HTTPS URL (e.g. `https://1a2b-3c4d.ngrok-free.app`) and configure it on Twilio Sandbox settings:
- **Sandbox Configuration -> When a message comes in**: `https://1a2b-3c4d.ngrok-free.app/whatsapp-webhook`
- **Method**: `POST`

### Testing Checklist
- [x] Run `GET http://localhost:5000/health` -> Expect HTTP 200 `{"status": "ok"}`.
- [x] Send `hi` via WhatsApp sandbox -> Expect main menu response.
- [x] Send `1` -> Expect catalog.
- [x] Send `buy 1` -> Expect order confirmation and inventory stock count decremented by 1.
- [x] Send `track` -> Expect current status of order ID.
