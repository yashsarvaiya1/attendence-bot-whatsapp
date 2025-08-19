# test_whatsapp.py
from services.whatsapp import WhatsAppService

whatsapp = WhatsAppService()
success = whatsapp.send_message("Debug test message")
print(f"Message send {'successful' if success else 'failed'}")
