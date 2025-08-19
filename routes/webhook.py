# routes/webhook.py
from fastapi import APIRouter, Request, HTTPException
from dotenv import load_dotenv
import os
import logging
from utils.parser import parse_attendance_message
from routes.attendance import update_attendance_records
from services.whatsapp import WhatsAppService
from datetime import datetime
import pytz

load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter()

# Authorized WhatsApp numbers (add your number here)
AUTHORIZED_WA_IDS = [os.getenv("WHATSAPP_TO", "918511383287")]

# WhatsApp webhook verification token (set this in your .env)
WEBHOOK_VERIFY_TOKEN = os.getenv("WEBHOOK_VERIFY_TOKEN", "your_verification_token_here")

whatsapp_service = WhatsAppService()


@router.get("/whatsapp")
async def verify_webhook(request: Request):
    """Verify WhatsApp webhook"""
    try:
        # Get query parameters
        mode = request.query_params.get("hub.mode")
        token = request.query_params.get("hub.verify_token")
        challenge = request.query_params.get("hub.challenge")

        # Verify the webhook
        if mode == "subscribe" and token == WEBHOOK_VERIFY_TOKEN:
            logger.info("Webhook verified successfully")
            return int(challenge)
        else:
            logger.warning("Webhook verification failed")
            raise HTTPException(status_code=403, detail="Forbidden")

    except Exception as e:
        logger.error(f"Error verifying webhook: {e}")
        raise HTTPException(status_code=400, detail="Bad Request")


@router.post("/whatsapp")
async def handle_webhook(request: Request):
    """Handle incoming WhatsApp messages"""
    try:
        body = await request.json()
        logger.info(f"Received webhook: {body}")

        # Process webhook data
        if "entry" in body:
            for entry in body["entry"]:
                if "changes" in entry:
                    for change in entry["changes"]:
                        if change.get("field") == "messages":
                            process_messages(change.get("value", {}))

        return {"status": "ok"}

    except Exception as e:
        logger.error(f"Error handling webhook: {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error")


def process_messages(value: dict):
    """Process incoming WhatsApp messages"""
    try:
        messages = value.get("messages", [])

        for message in messages:
            # Extract message details
            from_number = message.get("from", "")
            message_type = message.get("type", "")

            # Check if sender is authorized
            if from_number not in AUTHORIZED_WA_IDS:
                logger.warning(f"Unauthorized message from: {from_number}")
                continue

            # Process text messages only
            if message_type == "text":
                text_body = message.get("text", {}).get("body", "")
                logger.info(f"Processing message from {from_number}: {text_body}")

                # Parse attendance message
                parsed_data = parse_attendance_message(text_body)

                if parsed_data:
                    # Update attendance records
                    today = datetime.now(pytz.timezone("Asia/Kolkata")).strftime(
                        "%Y-%m-%d"
                    )
                    success = update_attendance_records(today, parsed_data)

                    if success:
                        response_msg = (
                            f"✅ Attendance updated for {len(parsed_data)} person(s):\n"
                        )
                        for name in parsed_data.keys():
                            response_msg += f"• {name.capitalize()}\n"

                        whatsapp_service.send_message(response_msg)
                        logger.info(
                            f"Attendance updated successfully for: {list(parsed_data.keys())}"
                        )
                    else:
                        whatsapp_service.send_message(
                            "❌ Failed to update attendance. Please try again."
                        )
                        logger.error("Failed to update attendance records")
                else:
                    # Send help message for invalid format
                    help_msg = """❓ Invalid format. Please use:

📝 Format examples:
• Kishan 9 in
• Kishan 09:00 in  
• Sanat 10:30 out
• Akshay absent

💡 Multiple entries:
Kishan 9 in, Sanat 10:30 out, Akshay absent

⏰ Time formats accepted: 9, 09:00, 10:30"""

                    whatsapp_service.send_message(help_msg)
                    logger.info(f"Sent help message for invalid format: {text_body}")

    except Exception as e:
        logger.error(f"Error processing messages: {e}")
