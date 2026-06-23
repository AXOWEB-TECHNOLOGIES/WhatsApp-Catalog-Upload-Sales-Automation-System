# WhatsApp AI Sales Automation System 🤖🏪

A production-grade, code-first Python Flask backend that automates the entire sales journey through WhatsApp. It separates concerns into clear layers: API Controller ➡️ Service Layer ➡️ Data Access Layer ➡️ SQLite database.

WhatsApp itself serves as the user interface—eliminating frontend overhead and focusing 100% on backend engineering. Unrecognized inputs dynamically fallback to a context-aware **Groq Llama-3.1 AI Sales Assistant** which answers user queries using the products in the catalog database.

---

## 🎯 Key Features

*   **CRM Registration**: Automatically identifies incoming numbers and registers new leads in SQLite.
*   **Product Catalog**: Renders a clean listing of available catalog items upon command.
*   **Order Fulfillment**: Automates ordering via WhatsApp commands (e.g., `buy 2`), handles secure inventory stock decrements, and converts lead status.
*   **Order Tracking**: Allows customers to view the shipping status of their latest order.
*   **Conversational Groq AI Assistant**: Utilizes Groq LLM API (`llama-3.1-8b-instant`) to conversationally explain products and answer questions.
*   **Background Cron Job Scheduler**:
    *   **Payment Reminders**: Periodically scans database for unpaid orders and reminds customers.
    *   **Daily sales performance reports**: Compiles revenue, leads, and conversion metrics, texting them to the administrator.

---

## 🛠️ Tech Stack

*   **Language**: Python 3.10+
*   **Framework**: Flask (API Routing & blueprints)
*   **Database**: SQLite (Zero-config development database)
*   **Integration**: Twilio WhatsApp Business API
*   **AI Engine**: Groq API (Llama 3.1)
*   **Background Jobs**: APScheduler (Cron-style background threads)

---

## 📂 Folder Structure

```text
whatsapp-catalogue/
├── .env
├── .gitignore
├── requirements.txt
├── config.py
├── app.py
├── schema.sql
├── db/
│   ├── connection.py
│   └── database.db (gitignored)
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

## 🔧 Local Installation & Setup

### 1. Clone the repository
```bash
git clone https://github.com/AXOWEB-TECHNOLOGIES/WhatsApp-Catalog-Upload-Sales-Automation-System.git
cd WhatsApp-Catalog-Upload-Sales-Automation-System
```

### 2. Set up virtual environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables (`.env`)
Create a `.env` file in the root directory (do not commit this file to git):
```env
TWILIO_ACCOUNT_SID=your_twilio_account_sid
TWILIO_AUTH_TOKEN=your_twilio_auth_token
TWILIO_WHATSAPP_FROM=whatsapp:+14155238886
DATABASE_PATH=db/database.db
FLASK_SECRET_KEY=your_flask_secret_key
ADMIN_PHONE=your_admin_phone_number_in_e164
GROQ_API_KEY=your_groq_api_key_here
```

### 5. Initialize & Seed database
Run the DB script to create tables and load default products catalog:
```bash
python db/connection.py
```

### 6. Run the application
```bash
python app.py
```

---

## 📞 Testing Webhooks via Twilio & localhost.run

1. Fire up a free tunnel using SSH loopback to get a public HTTPS link:
   ```bash
   ssh -R 80:127.0.0.1:5000 nokey@localhost.run
   ```
2. Copy the generated HTTPS forwarding link (e.g., `https://xxxxxx.lhr.life`).
3. Open your **Twilio Console** ➡️ **Messaging** ➡️ **Try it out** ➡️ **WhatsApp Sandbox settings**.
4. In the webhook text box **"When a message comes in"**, paste:
   `https://xxxxxx.lhr.life/whatsapp-webhook`
5. Select **`POST`** as the HTTP method and click **Save**.
6. Send `hi` to your Sandbox number on WhatsApp to test!

---

## 🧪 REST API Endpoints

| Method | Endpoint | Description | Payload Example |
| :--- | :--- | :--- | :--- |
| **GET** | `/health` | Server & DB health check status | *None* |
| **POST** | `/create-lead` | Create/update lead & trigger welcome SMS | `{"name": "Jane", "phone": "+1234567890"}` |
| **GET** | `/leads` | List all leads | *None* |
| **GET** | `/products` | List all seeded products | *None* |
| **POST** | `/create-order` | Order checkout (reduces stock by 1) | `{"lead_id": 1, "product_id": 2}` |
| **GET** | `/orders` | View list of all orders | *None* |
| **POST** | `/whatsapp-webhook` | Inbound WhatsApp listener | Form urlencoded payload from Twilio |
