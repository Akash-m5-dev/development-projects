import requests
import json
from typing import Dict, List, Optional, Any
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class RasaClient:
    def __init__(self, rasa_url: str = "http://localhost:5005"):
        self.rasa_url = rasa_url.rstrip('/')
        self.webhook_url = f"{self.rasa_url}/webhooks/rest/webhook"
        self.parse_url = f"{self.rasa_url}/model/parse"
        self.status_url = f"{self.rasa_url}/status"
        self.timeout = 30
        
    def send_message_sync(self, message: str, sender_id: str) -> Dict[str, Any]:
        payload = {
            "sender": sender_id,
            "message": message
        }
        
        try:
            response = requests.post(
                self.webhook_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=self.timeout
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
                
        except requests.exceptions.Timeout:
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
    
    def parse_message_sync(self, message: str) -> Dict[str, Any]:
        payload = {
            "text": message
        }
        
        try:
            response = requests.post(
                self.parse_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=self.timeout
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
    
    def get_intent_and_entities(self, message: str) -> Dict[str, Any]:
        parse_result = self.parse_message_sync(message)
        
        if not parse_result["success"]:
            return {
                "success": False,
                "error": parse_result.get("error", "Unknown error"),
                "intent": None,
                "entities": [],
                "confidence": 0.0
            }
        
        intent = parse_result.get("intent", {})
        entities = parse_result.get("entities", [])
        
        return {
            "success": True,
            "intent": intent.get("name", "unknown"),
            "confidence": intent.get("confidence", 0.0),
            "entities": self._process_entities(entities),
            "raw_entities": entities,
            "message": message,
            "timestamp": datetime.now().isoformat()
        }
    
    def _process_entities(self, entities: List[Dict]) -> Dict[str, List[str]]:
        processed = {}
        
        for entity in entities:
            entity_type = entity.get("entity", "unknown")
            entity_value = entity.get("value", "")
            
            if entity_type not in processed:
                processed[entity_type] = []
            
            if entity_value not in processed[entity_type]:
                processed[entity_type].append(entity_value)
        
        return processed
    
    def extract_appointment_info(self, message: str) -> Dict[str, Any]:
        result = self.get_intent_and_entities(message)
        
        if not result["success"]:
            return {
                "success": False,
                "error": result["error"]
            }
        
        entities = result.get("entities", {})
        
        appointment_info = {
            "success": True,
            "intent": result["intent"],
            "confidence": result["confidence"],
            "date": entities.get("date", []),
            "time": entities.get("time", []),
            "doctor": entities.get("doctor_name", []),
            "specialty": entities.get("specialty", []),
            "patient_name": entities.get("person", []),
            "phone": entities.get("phone", []),
            "symptoms": entities.get("symptom", []),
            "urgency": entities.get("urgency", []),
            "original_message": message
        }
        
        return appointment_info
    
    def check_rasa_status(self) -> Dict[str, Any]:
        try:
            response = requests.get(self.status_url, timeout=10)
            
            if response.status_code == 200:
                status_data = response.json()
                return {
                    "success": True,
                    "status": "online",
                    "version": status_data.get("version", "unknown"),
                    "model_file": status_data.get("model_file", "unknown"),
                    "timestamp": datetime.now().isoformat()
                }
            else:
                return {
                    "success": False,
                    "status": "error",
                    "error": f"HTTP {response.status_code}"
                }
                
        except Exception as e:
            return {
                "success": False,
                "status": "offline",
                "error": str(e)
            }
    
    def get_conversation_responses(self, message: str, sender_id: str) -> List[str]:
        result = self.send_message_sync(message, sender_id)
        
        if not result["success"]:
            return ["I'm sorry, I'm having trouble processing your request right now."]
        
        responses = result.get("responses", [])
        text_responses = []
        
        for response in responses:
            if "text" in response:
                text_responses.append(response["text"])
        
        return text_responses if text_responses else ["I understand, but I'm not sure how to respond to that."]
    
    def is_appointment_intent(self, message: str, threshold: float = 0.7) -> bool:
        result = self.get_intent_and_entities(message)
        
        if not result["success"]:
            return False
        
        intent = result["intent"]
        confidence = result["confidence"]
        
        appointment_intents = [
            "book_appointment",
            "schedule_appointment",
            "make_appointment",
            "appointment_request"
        ]
        
        return intent in appointment_intents and confidence >= threshold
    
    def is_cancellation_intent(self, message: str, threshold: float = 0.7) -> bool:
        result = self.get_intent_and_entities(message)
        
        if not result["success"]:
            return False
        
        intent = result["intent"]
        confidence = result["confidence"]
        
        cancellation_intents = [
            "cancel_appointment",
            "reschedule_appointment",
            "change_appointment"
        ]
        
        return intent in cancellation_intents and confidence >= threshold

def test_rasa_client():
    client = RasaClient()
    
    print("=== Rasa Status Check ===")
    status = client.check_rasa_status()
    print(json.dumps(status, indent=2))
    
    if not status["success"]:
        print("Rasa server is not available. Please start Rasa server first.")
        return
    
    test_messages = [
        "I want to book an appointment with Dr. Smith tomorrow at 3 PM",
        "Cancel my appointment on Monday",
        "Is Dr. Johnson available next week?",
        "I have a headache and need to see a doctor",
        "Hello, how are you?"
    ]
    
    print("\n=== Testing Message Processing ===")
    for message in test_messages:
        print(f"\nMessage: '{message}'")
        
        # Test intent and entity extraction
        result = client.get_intent_and_entities(message)
        print(f"Intent: {result.get('intent')} (confidence: {result.get('confidence', 0):.2f})")
        print(f"Entities: {result.get('entities', {})}")
        
        # Test appointment info extraction
        if client.is_appointment_intent(message):
            appointment_info = client.extract_appointment_info(message)
            print(f"Appointment Info: {appointment_info}")
        
        # Test conversation responses
        responses = client.get_conversation_responses(message, "test_user")
        print(f"Bot Responses: {responses}")
        
        print("-" * 50)

if __name__ == "__main__":
    test_rasa_client()