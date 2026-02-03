from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Optional, Dict, Any
import json
import asyncio
from datetime import datetime

router = APIRouter()

class WhatsAppMessage(BaseModel):
    phone: str
    message: str
    timestamp: Optional[datetime] = None
    message_type: str = "text"

class WhatsAppResponse(BaseModel):
    phone: str
    message: str
    success: bool = True

class WebhookPayload(BaseModel):
    entry: list
    object: str

message_queue = asyncio.Queue()

@router.post("/webhook")
async def whatsapp_webhook(payload: Dict[Any, Any]):
    try:
        if "entry" in payload:
            for entry in payload["entry"]:
                if "changes" in entry:
                    for change in entry["changes"]:
                        if change.get("field") == "messages":
                            value = change.get("value", {})
                            messages = value.get("messages", [])
                            
                            for message in messages:
                                phone = message.get("from", "")
                                text = ""
                                
                                if message.get("type") == "text":
                                    text = message.get("text", {}).get("body", "")
                                
                                whatsapp_msg = WhatsAppMessage(
                                    phone=phone,
                                    message=text,
                                    timestamp=datetime.now(),
                                    message_type=message.get("type", "text")
                                )
                                
                                await message_queue.put(whatsapp_msg)
        
        return {"status": "received"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/webhook")
async def verify_webhook(hub_mode: str, hub_verify_token: str, hub_challenge: str):
    verify_token = "hospital_bot_token_123"
    
    if hub_mode == "subscribe" and hub_verify_token == verify_token:
        return int(hub_challenge)
    else:
        raise HTTPException(status_code=403, detail="Forbidden")

@router.post("/send")
async def send_message(response: WhatsAppResponse):
    try:
        print(f"Sending message to {response.phone}: {response.message}")
        return {"status": "sent", "phone": response.phone}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/messages")
async def get_pending_messages():
    messages = []
    try:
        while not message_queue.empty():
            msg = await asyncio.wait_for(message_queue.get(), timeout=0.1)
            messages.append(msg)
    except asyncio.TimeoutError:
        pass
    
    return {"messages": messages, "count": len(messages)}

@router.post("/process")
async def process_message(message: WhatsAppMessage, background_tasks: BackgroundTasks):
    try:
        background_tasks.add_task(handle_message_processing, message)
        return {"status": "processing", "phone": message.phone}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def handle_message_processing(message: WhatsAppMessage):
    print(f"Processing message from {message.phone}: {message.message}")
    
    response_text = "Thank you for contacting our hospital. How can I help you today?"
    
    if "appointment" in message.message.lower():
        response_text = "I can help you book an appointment. Please provide your preferred date and time."
    elif "cancel" in message.message.lower():
        response_text = "I can help you cancel your appointment. Please provide your appointment reference number."
    elif "reschedule" in message.message.lower():
        response_text = "I can help you reschedule your appointment. Please provide your current appointment details."
    
    response = WhatsAppResponse(
        phone=message.phone,
        message=response_text
    )
    
    await asyncio.sleep(1)
    print(f"Auto-response sent to {response.phone}: {response.message}")