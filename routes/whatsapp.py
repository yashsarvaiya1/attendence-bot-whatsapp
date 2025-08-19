from fastapi import APIRouter, Request, HTTPException, status
import os

router = APIRouter()

AUTHORIZED_WA_IDS = os.getenv("AUTHORIZED_WA_IDS", "").split(",")

@router.post("/webhook")
async def whatsapp_webhook(request: Request):
    """
    Test endpoint: Receives incoming WhatsApp message JSON.
    Only accepts requests from AUTHORIZED_WA_IDS.
    """
    data = await request.json()

    # Example WhatsApp payload structure:
    # {
    #   "entry": [{
    #     "changes": [{
    #       "value": {
    #         "messages": [{
    #           "from": "919876543210",   # sender phone number (string)
    #           "text": { "body": "Kishan 9 in" }
    #         }]
    #       }
    #     }]
    #   }]
    # }

    try:
        message = data["entry"][0]["changes"][0]["value"]["messages"][0]
        sender = message["from"]
        text = message["text"]["body"]
    except (KeyError, IndexError):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid payload format"
        )

    # auth check
    if sender not in AUTHORIZED_WA_IDS:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Unauthorized sender"
        )

    return {
        "status": "success",
        "sender": sender,
        "text": text
    }
