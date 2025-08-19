# routes/webhook.py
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
        logger.info(f"📨 Received webhook: {body}")
        
        # Process webhook data
        if "entry" in body:
            for entry in body["entry"]:
                if "changes" in entry:
                    for change in entry["changes"]:
                        if change.get("field") == "messages":
                            await process_messages_async(change.get("value", {}))
        
        return {"status": "ok"}
        
    except Exception as e:
        logger.error(f"❌ Error handling webhook: {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error")

async def process_messages_async(value: dict):
    """Process incoming WhatsApp messages asynchronously"""
    try:
        messages = value.get("messages", [])
        
        for message in messages:
            # Extract message details
            from_number = message.get("from", "")
            message_type = message.get("type", "")
            
            logger.info(f"📱 Message from {from_number}, type: {message_type}")
            
            # Check if sender is authorized
            if from_number not in AUTHORIZED_WA_IDS:
                logger.warning(f"⚠️ Unauthorized message from: {from_number}")
                logger.info(f"Authorized numbers: {AUTHORIZED_WA_IDS}")
                continue
            
            # Process text messages only
            if message_type == "text":
                text_body = message.get("text", {}).get("body", "")
                logger.info(f"📝 Processing message: {text_body}")
                
                # Parse attendance message
                parsed_data = parse_attendance_message(text_body)
                logger.info(f"🔍 Parsed data: {parsed_data}")
                
                if parsed_data:
                    # Update attendance records
                    today = datetime.now(pytz.timezone("Asia/Kolkata")).strftime("%Y-%m-%d")
                    success, current_records = update_attendance_records_with_status(today, parsed_data)
                    
                    if success:
                        # Create detailed confirmation message
                        response_lines = ["✅ Attendance Updated Successfully!", ""]
                        
                        # Show what was updated
                        response_lines.append("📝 Updates Made:")
                        for name, data in parsed_data.items():
                            if data.get("status") == "absent":
                                response_lines.append(f"• {name.capitalize()} → Marked as Absent")
                            else:
                                action = "IN" if data.get("type") == "in" else "OUT"
                                response_lines.append(f"• {name.capitalize()} → {action} at {data.get('time')}")
                        
                        response_lines.append("")
                        response_lines.append("📊 Current Status for Today:")
                        
                        # Show current complete records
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
                            
                    else:
                        error_msg = "❌ Failed to update attendance. Please try again."
                        whatsapp_service.send_message(error_msg)
                        logger.error("❌ Failed to update attendance records")
                else:
                    # Send help message for invalid format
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
            else:
                logger.info(f"⏭️ Ignoring non-text message type: {message_type}")
            
    except Exception as e:
        logger.error(f"❌ Error processing messages: {e}")
        import traceback
        logger.error(f"Full traceback: {traceback.format_exc()}")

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
                    today = datetime.now(pytz.timezone("Asia/Kolkata")).strftime("%Y-%m-%d")
                    success, current_records = update_attendance_records_with_status(today, parsed_data)
                    
                    if success:
                        # Create detailed confirmation message
                        response_lines = ["✅ Attendance Updated Successfully!", ""]
                        
                        # Show what was updated
                        response_lines.append("📝 Updates Made:")
                        for name, data in parsed_data.items():
                            if data.get("status") == "absent":
                                response_lines.append(f"• {name.capitalize()} → Marked as Absent")
                            else:
                                action = "IN" if data.get("type") == "in" else "OUT"
                                response_lines.append(f"• {name.capitalize()} → {action} at {data.get('time')}")
                        
                        response_lines.append("")
                        response_lines.append("📊 Current Status for Today:")
                        
                        # Show current complete records
                        for name, record in current_records.items():
                            if record.status == "absent":
                                response_lines.append(f"❌ {name.capitalize()} - Absent")
                            else:
                                in_time = record.in_time or "Not marked"
                                out_time = record.out_time or "Not marked"
                                response_lines.append(f"👤 {name.capitalize()} - IN: {in_time} | OUT: {out_time}")
                        
                        response_msg = "\n".join(response_lines)
                        whatsapp_service.send_message(response_msg)
                        logger.info(f"Attendance updated successfully for: {list(parsed_data.keys())}")
                    else:
                        whatsapp_service.send_message("❌ Failed to update attendance. Please try again.")
                        logger.error("Failed to update attendance records")
                else:
                    # Send help message for invalid format
                    help_msg = """❓ Invalid format. Please use:

📝 Format examples:
• kishan 10 in, sanat 9:30 in
• kishan 16 out
• akshay absent

💡 Multiple entries (comma or new line):
kishan 9 in, sanat 10:30 out, akshay absent

⏰ Time formats: 9, 09:00, 10:30, 16:45
📅 Updates same day record automatically"""
                    
                    whatsapp_service.send_message(help_msg)
                    logger.info(f"Sent help message for invalid format: {text_body}")
            
    except Exception as e:
        logger.error(f"Error processing messages: {e}")
