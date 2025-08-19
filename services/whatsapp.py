# services/whatsapp.py
import requests
from dotenv import load_dotenv
import os

load_dotenv()

WHATSAPP_TOKEN = os.getenv("WHATSAPP_TOKEN")
WHATSAPP_PHONE_NUMBER_ID = os.getenv("WHATSAPP_PHONE_NUMBER_ID")
WHATSAPP_API_VERSION = os.getenv("WHATSAPP_API_VERSION")
WHATSAPP_TO = os.getenv("WHATSAPP_TO")

class WhatsAppService:
    def __init__(self):
        self.base_url = f"https://graph.facebook.com/{WHATSAPP_API_VERSION}/{WHATSAPP_PHONE_NUMBER_ID}/messages"
        self.headers = {
            "Authorization": f"Bearer {WHATSAPP_TOKEN}",
            "Content-Type": "application/json"
        }

    def send_message(self, message: str) -> bool:
        """Send a freeform text message via WhatsApp API."""
        payload = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": WHATSAPP_TO,
            "type": "text",
            "text": {"body": message}
        }
        response = requests.post(self.base_url, json=payload, headers=self.headers)
        if response.status_code == 200:
            print(f"Message sent: {message}")
            return True
        else:
            print(f"Failed to send message: Status {response.status_code}, Response: {response.text}")
            return False
