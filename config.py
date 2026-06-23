import os
from pathlib import Path
from dotenv import load_dotenv

# Base directory of the project
BASE_DIR = Path(__file__).resolve().parent

# Load environment variables from .env file
load_dotenv(dotenv_path=BASE_DIR / ".env")

class Config:
    SECRET_KEY = os.environ.get("FLASK_SECRET_KEY", "dev_secret_key")
    DATABASE_PATH = os.environ.get("DATABASE_PATH", "db/database.db")
    
    # Twilio API Credentials
    TWILIO_ACCOUNT_SID = os.environ.get("TWILIO_ACCOUNT_SID")
    TWILIO_AUTH_TOKEN = os.environ.get("TWILIO_AUTH_TOKEN")
    TWILIO_WHATSAPP_FROM = os.environ.get("TWILIO_WHATSAPP_FROM", "whatsapp:+14155238886")
    
    # Administration configurations
    ADMIN_PHONE = os.environ.get("ADMIN_PHONE")
    
    # Groq AI Configuration
    GROQ_API_KEY = os.environ.get("GROQ_API_KEY")

    @classmethod
    def validate(cls):
        """Validate crucial configurations are present."""
        errors = []
        if not cls.TWILIO_ACCOUNT_SID:
            errors.append("TWILIO_ACCOUNT_SID is missing in .env")
        if not cls.TWILIO_AUTH_TOKEN:
            errors.append("TWILIO_AUTH_TOKEN is missing in .env")
        if not cls.TWILIO_WHATSAPP_FROM:
            errors.append("TWILIO_WHATSAPP_FROM is missing in .env")
            
        if errors:
            print("[Warning] Configuration errors detected:")
            for err in errors:
                print(f"  - {err}")
            print("[Warning] Some WhatsApp integrations may fail.")
