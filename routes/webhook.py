from fastapi import APIRouter, Request, HTTPException
from dotenv import load_dotenv
import os
import logging
from utils.parser import parse_attendance_message
from routes.attendance import update_attendance_records_with_status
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
# For debugging, allow all numbers temporarily (comment out in production)
# AUTHORIZED_WA_IDS = []

# WhatsApp webhook verification token
WEBHOOK_VERIFY_TOKEN = os.getenv("WEBHOOK_VERIFY_TOKEN", "attendance_bot_secure_token_2024")

whatsapp_service = WhatsAppService()

@router.get("/whatsapp")
async def verify_webhook(request: Request):
    """Verify WhatsApp webhook"""
    try:
        mode = request.query_params.get("hub.mode")
        token = request.query_params.get("hub.verify_token")
        challenge = request.query_params.get("hub.challenge")
        
        logger.info(f"Verifying webhook: mode={mode}, token={token}, challenge={challenge}")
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
        logger.info(f"📨 Received webhook: {body}")
        
        # Process webhook data
        if "entry" not in body:
            logger.error("Invalid webhook payload: missing 'entry'")
            whatsapp_service.send_message("❌ Error: Invalid webhook payload received.")
            return {"status": "error", "message": "Invalid payload"}
        
        for entry in body["entry"]:
            if "changes" not in entry:
                logger.error("Invalid webhook payload: missing 'changes'")
                continue
            for change in entry["changes"]:
                if change.get("field") != "messages":
                    logger.info(f"Ignoring non-message change: {change.get('field')}")
                    continue
                await process_messages_async(change.get("value", {}))
        
        return {"status": "ok"}
        
    except Exception as e:
        logger.error(f"❌ Error handling webhook: {e}", exc_info=True)
        whatsapp_service.send_message(f"❌ Server error: Unable to process message. Please try again.")
        return {"status": "error", "message": str(e)}

async def process_messages_async(value: dict):
    """Process incoming WhatsApp messages asynchronously"""
    try:
        messages = value.get("messages", [])
        if not messages:
            logger.info("No messages in webhook payload")
            whatsapp_service.send_message("❌ No messages found in webhook payload.")
            return
        
        for message in messages:
            from_number = message.get("from", "")
            message_type = message.get("type", "")
            logger.info(f"📱 Message from {from_number}, type: {message_type}")
            
            # Skip unauthorized numbers (commented for debugging)
            if AUTHORIZED_WA_IDS and from_number not in AUTHORIZED_WA_IDS:
                logger.warning(f"⚠️ Unauthorized message from: {from_number}")
                logger.info(f"Authorized numbers: {AUTHORIZED_WA_IDS}")
                whatsapp_service.send_message(f"❌ Unauthorized number: {from_number}. Please use an authorized number.")
                continue
            
            if message_type != "text":
                logger.info(f"⏭️ Ignoring non-text message type: {message_type}")
                whatsapp_service.send_message(f"❌ Only text messages are supported, received: {message_type}")
                continue
            
            text_body = message.get("text", {}).get("body", "")
            logger.info(f"📝 Processing message: {text_body}")
            
            parsed_data = parse_attendance_message(text_body)
            logger.info(f"🔍 Parsed data: {parsed_data}")
            
            if not parsed_data:
                help_msg = """❓ Invalid format. Please use:

📝 Format examples:
• kishan - 10 - in, sanat - 9:30 - in
• kishan 16 out
• akshay absent

💡 Multiple entries (comma or new line):
kishan - 9 - in, sanat - 10:30 - out, akshay - absent

⏰ Time formats: 9, 09:00, 10:30, 16:45
📅 Updates same day record automatically"""
                whatsapp_service.send_message(help_msg)
                logger.info(f"📤 Sent help message for invalid format: {text_body}")
                continue
            
            today = datetime.now(pytz.timezone("Asia/Kolkata")).strftime("%Y-%m-%d")
            success, current_records = update_attendance_records_with_status(today, parsed_data)
            
            if success:
                response_lines = ["✅ Attendance Updated Successfully!", ""]
                response_lines.append("📝 Updates Made:")
                for name, data in parsed_data.items():
                    if data.get("status") == "absent":
                        response_lines.append(f"• {name.capitalize()} → Marked as Absent")
                    else:
                        action = "IN" if data.get("type") == "in" else "OUT"
                        response_lines.append(f"• {name.capitalize()} → {action} at {data.get('time')}")
                
                response_lines.append("")
                response_lines.append("📊 Current Status for Today:")
                for name, record in current_records.items():
                    if record.status == "absent":
                        response_lines.append(f"❌ {name.capitalize()} - Absent")
                    else:
                        in_time = record.in_time or "Not marked"
                        out_time = record.out_time or "Not marked"
                        response_lines.append(f"👤 {name.capitalize()} - IN: {in_time} | OUT: {out_time}")
                
                response_msg = "\n".join(response_lines)
                success = whatsapp_service.send_message(response_msg)
                
                if success:
                    logger.info(f"✅ Confirmation sent for: {list(parsed_data.keys())}")
                else:
                    logger.error("❌ Failed to send confirmation message")
                    whatsapp_service.send_message("❌ Failed to send confirmation. Attendance updated.")
            else:
                error_msg = "❌ Failed to update attendance. Please try again."
                whatsapp_service.send_message(error_msg)
                logger.error("❌ Failed to update attendance records")
            
    except Exception as e:
        logger.error(f"❌ Error processing messages: {e}", exc_info=True)
        whatsapp_service.send_message(f"❌ Error processing message: {str(e)}. Please try again.")
