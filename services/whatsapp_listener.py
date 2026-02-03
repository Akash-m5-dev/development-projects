import asyncio
import json
import aiohttp
from datetime import datetime
from typing import Optional, Dict, Any
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class WhatsAppListener:
    def __init__(self):
        self.is_listening = False
        self.session: Optional[aiohttp.ClientSession] = None
        self.rasa_url = "http://localhost:5005"
        self.webhook_url = "http://localhost:8000/api/whatsapp"
        
    async def start_listening(self):
        self.is_listening = True
        self.session = aiohttp.ClientSession()
        logger.info("WhatsApp Listener started")
        
        while self.is_listening:
            try:
                await self.check_messages()
                await asyncio.sleep(2)
            except Exception as e:
                logger.error(f"Error in listener loop: {e}")
                await asyncio.sleep(5)
    
    async def stop_listening(self):
        self.is_listening = False
        if self.session:
            await self.session.close()
        logger.info("WhatsApp Listener stopped")
    
    async def check_messages(self):
        try:
            async with self.session.get(f"{self.webhook_url}/messages") as response:
                if response.status == 200:
                    data = await response.json()
                    messages = data.get("messages", [])
                    
                    for message in messages:
                        await self.process_message(message)
        except Exception as e:
            logger.error(f"Error checking messages: {e}")
    
    async def process_message(self, message: Dict[Any, Any]):
        try:
            phone = message.get("phone", "")
            text = message.get("message", "")
            
            logger.info(f"Processing message from {phone}: {text}")
            
            rasa_response = await self.send_to_rasa(text, phone)
            
            if rasa_response:
                for response in rasa_response:
                    response_text = response.get("text", "")
                    if response_text:
                        await self.send_whatsapp_message(phone, response_text)
            else:
                await self.send_default_response(phone, text)
                
        except Exception as e:
            logger.error(f"Error processing message: {e}")
    
    async def send_to_rasa(self, message: str, sender_id: str) -> Optional[list]:
        try:
            payload = {
                "sender": sender_id,
                "message": message
            }
            
            async with self.session.post(
                f"{self.rasa_url}/webhooks/rest/webhook",
                json=payload,
                headers={"Content-Type": "application/json"}
            ) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    logger.warning(f"Rasa returned status {response.status}")
                    return None
        except Exception as e:
            logger.error(f"Error sending to Rasa: {e}")
            return None
    
    async def send_whatsapp_message(self, phone: str, message: str):
        try:
            payload = {
                "phone": phone,
                "message": message,
                "success": True
            }
            
            async with self.session.post(
                f"{self.webhook_url}/send",
                json=payload,
                headers={"Content-Type": "application/json"}
            ) as response:
                if response.status == 200:
                    logger.info(f"Message sent to {phone}")
                else:
                    logger.error(f"Failed to send message, status: {response.status}")
        except Exception as e:
            logger.error(f"Error sending WhatsApp message: {e}")
    
    async def send_default_response(self, phone: str, original_message: str):
        default_responses = {
            "greeting": "Hello! Welcome to our hospital. How can I assist you today?",
            "appointment": "I can help you book an appointment. Please let me know your preferred date and time.",
            "emergency": "For medical emergencies, please call 911 immediately or visit our emergency department.",
            "hours": "Our hospital is open 24/7. Regular clinic hours are Monday-Friday 8AM-6PM.",
            "default": "Thank you for contacting us. A representative will assist you shortly."
        }
        
        message_lower = original_message.lower()
        response_key = "default"
        
        if any(word in message_lower for word in ["hello", "hi", "hey"]):
            response_key = "greeting"
        elif any(word in message_lower for word in ["appointment", "book", "schedule"]):
            response_key = "appointment"
        elif any(word in message_lower for word in ["emergency", "urgent", "help"]):
            response_key = "emergency"
        elif any(word in message_lower for word in ["hours", "time", "open"]):
            response_key = "hours"
        
        await self.send_whatsapp_message(phone, default_responses[response_key])
    
    async def handle_appointment_booking(self, phone: str, message: str):
        steps = [
            "Please provide your full name:",
            "What is your preferred date? (YYYY-MM-DD format)",
            "What is your preferred time? (HH:MM format)",
            "Which department would you like to visit?",
            "Thank you! Your appointment request has been submitted."
        ]
        
        for step in steps:
            await self.send_whatsapp_message(phone, step)
            await asyncio.sleep(1)
    
    async def validate_appointment_data(self, data: Dict[str, Any]) -> bool:
        required_fields = ["name", "date", "time", "department"]
        return all(field in data and data[field] for field in required_fields)