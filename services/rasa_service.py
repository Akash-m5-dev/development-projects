import httpx
import asyncio
from typing import Dict, List, Optional, Any
import logging
from datetime import datetime
import json

logger = logging.getLogger(__name__)

class RasaService:
    def __init__(self, rasa_url: str = "http://localhost:5005"):
        self.rasa_url = rasa_url.rstrip('/')
        self.webhook_url = f"{self.rasa_url}/webhooks/rest/webhook"
        self.parse_url = f"{self.rasa_url}/model/parse"
        self.conversations_url = f"{self.rasa_url}/conversations"
        self.timeout = 30.0
        
    async def send_message(self, message: str, sender_id: str) -> Dict[str, Any]:
        payload = {
            "sender": sender_id,
            "message": message
        }
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    self.webhook_url,
                    json=payload,
                    headers={"Content-Type": "application/json"}
                )
                
                if response.status_code == 200:
                    bot_responses = response.json()
                    return {
                        "success": True,
                        "responses": bot_responses,
                        "sender_id": sender_id,
                        "message": message,
                        "timestamp": datetime.now().isoformat()
                    }
                else:
                    logger.error(f"Rasa webhook error: {response.status_code} - {response.text}")
                    return {
                        "success": False,
                        "error": f"HTTP {response.status_code}",
                        "message": message,
                        "sender_id": sender_id
                    }
                    
        except httpx.TimeoutException:
            logger.error(f"Timeout sending message to Rasa: {message}")
            return {
                "success": False,
                "error": "timeout",
                "message": message,
                "sender_id": sender_id
            }
        except Exception as e:
            logger.error(f"Error sending message to Rasa: {e}")
            return {
                "success": False,
                "error": str(e),
                "message": message,
                "sender_id": sender_id
            }
    
    async def parse_message(self, message: str) -> Dict[str, Any]:
        payload = {
            "text": message
        }
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    self.parse_url,
                    json=payload,
                    headers={"Content-Type": "application/json"}
                )
                
                if response.status_code == 200:
                    parse_data = response.json()
                    return {
                        "success": True,
                        "intent": parse_data.get("intent", {}),
                        "entities": parse_data.get("entities", []),
                        "text": parse_data.get("text", message),
                        "intent_ranking": parse_data.get("intent_ranking", []),
                        "timestamp": datetime.now().isoformat()
                    }
                else:
                    logger.error(f"Rasa parse error: {response.status_code} - {response.text}")
                    return {
                        "success": False,
                        "error": f"HTTP {response.status_code}",
                        "text": message
                    }
                    
        except Exception as e:
            logger.error(f"Error parsing message with Rasa: {e}")
            return {
                "success": False,
                "error": str(e),
                "text": message
            }
    
    async def get_conversation_tracker(self, sender_id: str) -> Dict[str, Any]:
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    f"{self.conversations_url}/{sender_id}/tracker",
                    headers={"Content-Type": "application/json"}
                )
                
                if response.status_code == 200:
                    tracker_data = response.json()
                    return {
                        "success": True,
                        "tracker": tracker_data,
                        "sender_id": sender_id,
                        "timestamp": datetime.now().isoformat()
                    }
                else:
                    return {
                        "success": False,
                        "error": f"HTTP {response.status_code}",
                        "sender_id": sender_id
                    }
                    
        except Exception as e:
            logger.error(f"Error getting conversation tracker: {e}")
            return {
                "success": False,
                "error": str(e),
                "sender_id": sender_id
            }
    
    async def extract_entities_by_type(self, message: str, entity_type: str) -> List[Dict[str, Any]]:
        parse_result = await self.parse_message(message)
        
        if not parse_result["success"]:
            return []
        
        entities = parse_result.get("entities", [])
        return [entity for entity in entities if entity.get("entity") == entity_type]
    
    async def get_intent_confidence(self, message: str) -> float:
        parse_result = await self.parse_message(message)
        
        if not parse_result["success"]:
            return 0.0
        
        intent = parse_result.get("intent", {})
        return intent.get("confidence", 0.0)
    
    async def is_intent_above_threshold(self, message: str, threshold: float = 0.7) -> bool:
        confidence = await self.get_intent_confidence(message)
        return confidence >= threshold
    
    async def get_top_intents(self, message: str, limit: int = 3) -> List[Dict[str, Any]]:
        parse_result = await self.parse_message(message)
        
        if not parse_result["success"]:
            return []
        
        intent_ranking = parse_result.get("intent_ranking", [])
        return intent_ranking[:limit]
    
    async def restart_conversation(self, sender_id: str) -> Dict[str, Any]:
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.conversations_url}/{sender_id}/tracker/events",
                    json={"event": "restart"},
                    headers={"Content-Type": "application/json"}
                )
                
                if response.status_code == 200:
                    return {
                        "success": True,
                        "message": "Conversation restarted",
                        "sender_id": sender_id
                    }
                else:
                    return {
                        "success": False,
                        "error": f"HTTP {response.status_code}",
                        "sender_id": sender_id
                    }
                    
        except Exception as e:
            logger.error(f"Error restarting conversation: {e}")
            return {
                "success": False,
                "error": str(e),
                "sender_id": sender_id
            }
    
    async def set_slot(self, sender_id: str, slot_name: str, slot_value: Any) -> Dict[str, Any]:
        event = {
            "event": "slot",
            "name": slot_name,
            "value": slot_value
        }
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.conversations_url}/{sender_id}/tracker/events",
                    json=event,
                    headers={"Content-Type": "application/json"}
                )
                
                if response.status_code == 200:
                    return {
                        "success": True,
                        "message": f"Slot '{slot_name}' set to '{slot_value}'",
                        "sender_id": sender_id,
                        "slot_name": slot_name,
                        "slot_value": slot_value
                    }
                else:
                    return {
                        "success": False,
                        "error": f"HTTP {response.status_code}",
                        "sender_id": sender_id
                    }
                    
        except Exception as e:
            logger.error(f"Error setting slot: {e}")
            return {
                "success": False,
                "error": str(e),
                "sender_id": sender_id
            }
    
    async def health_check(self) -> Dict[str, Any]:
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(f"{self.rasa_url}/status")
                
                if response.status_code == 200:
                    status_data = response.json()
                    return {
                        "success": True,
                        "status": "healthy",
                        "rasa_version": status_data.get("version", "unknown"),
                        "model_file": status_data.get("model_file", "unknown"),
                        "timestamp": datetime.now().isoformat()
                    }
                else:
                    return {
                        "success": False,
                        "status": "unhealthy",
                        "error": f"HTTP {response.status_code}"
                    }
                    
        except Exception as e:
            return {
                "success": False,
                "status": "unreachable",
                "error": str(e)
            }

class RasaMessageProcessor:
    def __init__(self, rasa_service: RasaService):
        self.rasa_service = rasa_service
        
    async def process_hospital_message(self, message: str, sender_id: str) -> Dict[str, Any]:
        parse_result = await self.rasa_service.parse_message(message)
        
        if not parse_result["success"]:
            return {
                "success": False,
                "error": "Failed to parse message",
                "fallback_response": "I'm sorry, I couldn't understand your message. Please try again."
            }
        
        intent = parse_result.get("intent", {})
        entities = parse_result.get("entities", [])
        confidence = intent.get("confidence", 0.0)
        
        processed_result = {
            "success": True,
            "intent_name": intent.get("name", "unknown"),
            "confidence": confidence,
            "entities": self._format_entities(entities),
            "original_message": message,
            "sender_id": sender_id,
            "timestamp": datetime.now().isoformat()
        }
        
        if confidence < 0.5:
            processed_result["needs_clarification"] = True
            processed_result["suggested_response"] = "I'm not sure I understood correctly. Could you please rephrase your request?"
        
        if intent.get("name") == "book_appointment":
            processed_result["appointment_data"] = self._extract_appointment_data(entities)
        elif intent.get("name") == "cancel_appointment":
            processed_result["cancellation_data"] = self._extract_cancellation_data(entities)
        elif intent.get("name") == "ask_doctor_availability":
            processed_result["availability_query"] = self._extract_availability_data(entities)
        
        return processed_result
    
    def _format_entities(self, entities: List[Dict]) -> Dict[str, List[Dict]]:
        formatted = {}
        for entity in entities:
            entity_type = entity.get("entity", "unknown")
            if entity_type not in formatted:
                formatted[entity_type] = []
            
            formatted[entity_type].append({
                "value": entity.get("value"),
                "confidence": entity.get("confidence", 0.0),
                "start": entity.get("start"),
                "end": entity.get("end"),
                "extractor": entity.get("extractor")
            })
        
        return formatted
    
    def _extract_appointment_data(self, entities: List[Dict]) -> Dict[str, Any]:
        appointment_data = {}
        
        for entity in entities:
            entity_type = entity.get("entity")
            entity_value = entity.get("value")
            
            if entity_type == "date":
                appointment_data["preferred_date"] = entity_value
            elif entity_type == "time":
                appointment_data["preferred_time"] = entity_value
            elif entity_type == "doctor_name":
                appointment_data["doctor_name"] = entity_value
            elif entity_type == "specialty":
                appointment_data["specialty"] = entity_value
            elif entity_type == "person":
                appointment_data["patient_name"] = entity_value
        
        return appointment_data
    
    def _extract_cancellation_data(self, entities: List[Dict]) -> Dict[str, Any]:
        cancellation_data = {}
        
        for entity in entities:
            entity_type = entity.get("entity")
            entity_value = entity.get("value")
            
            if entity_type == "appointment_id":
                cancellation_data["appointment_id"] = entity_value
            elif entity_type == "date":
                cancellation_data["appointment_date"] = entity_value
            elif entity_type == "doctor_name":
                cancellation_data["doctor_name"] = entity_value
        
        return cancellation_data
    
    def _extract_availability_data(self, entities: List[Dict]) -> Dict[str, Any]:
        availability_data = {}
        
        for entity in entities:
            entity_type = entity.get("entity")
            entity_value = entity.get("value")
            
            if entity_type == "doctor_name":
                availability_data["doctor_name"] = entity_value
            elif entity_type == "specialty":
                availability_data["specialty"] = entity_value
            elif entity_type == "date":
                availability_data["date"] = entity_value
        
        return availability_data

async def main():
    rasa_service = RasaService()
    processor = RasaMessageProcessor(rasa_service)
    
    health = await rasa_service.health_check()
    print("Rasa Health Check:", json.dumps(health, indent=2))
    
    test_messages = [
        "I want to book an appointment with Dr. Smith tomorrow at 2 PM",
        "Cancel my appointment on Friday",
        "Is Dr. Johnson available next week?",
        "Hello, I need help with scheduling"
    ]
    
    for message in test_messages:
        print(f"\n--- Processing: '{message}' ---")
        
        result = await processor.process_hospital_message(message, "test_user_123")
        print(json.dumps(result, indent=2))
        
        await asyncio.sleep(1)

if __name__ == "__main__":
    asyncio.run(main())