#!/usr/bin/env python3

import asyncio
import json
from services.rasa_service import RasaService, RasaMessageProcessor
from services.rasa_client import RasaClient

async def test_async_rasa():
    print("=== Testing Async Rasa Service ===")
    
    rasa_service = RasaService()
    processor = RasaMessageProcessor(rasa_service)
    
    # Health check
    health = await rasa_service.health_check()
    print(f"Health Check: {json.dumps(health, indent=2)}")
    
    if not health["success"]:
        print("Rasa server not available for async tests")
        return
    
    test_messages = [
        "I want to book an appointment with Dr. Smith tomorrow at 2 PM",
        "Cancel my appointment on Friday with Dr. Johnson",
        "Is Dr. Brown available next Monday?",
        "I have chest pain and need urgent care",
        "What are your hospital hours?"
    ]
    
    for message in test_messages:
        print(f"\n--- Processing: '{message}' ---")
        
        # Parse message
        parse_result = await rasa_service.parse_message(message)
        print(f"Parse Result: {json.dumps(parse_result, indent=2)}")
        
        # Process with hospital-specific logic
        hospital_result = await processor.process_hospital_message(message, "async_test_user")
        print(f"Hospital Processing: {json.dumps(hospital_result, indent=2)}")
        
        # Send to Rasa for conversation
        conversation_result = await rasa_service.send_message(message, "async_test_user")
        print(f"Conversation Result: {json.dumps(conversation_result, indent=2)}")
        
        await asyncio.sleep(1)

def test_sync_rasa():
    print("\n=== Testing Sync Rasa Client ===")
    
    client = RasaClient()
    
    # Status check
    status = client.check_rasa_status()
    print(f"Status Check: {json.dumps(status, indent=2)}")
    
    if not status["success"]:
        print("Rasa server not available for sync tests")
        return
    
    test_messages = [
        "Book me an appointment with cardiologist Dr. Smith on Monday at 10 AM",
        "I need to cancel my appointment tomorrow",
        "Show me available doctors for orthopedics",
        "I have fever and cough, need immediate consultation"
    ]
    
    for message in test_messages:
        print(f"\n--- Processing: '{message}' ---")
        
        # Get intent and entities
        intent_result = client.get_intent_and_entities(message)
        print(f"Intent & Entities: {json.dumps(intent_result, indent=2)}")
        
        # Extract appointment info
        appointment_info = client.extract_appointment_info(message)
        print(f"Appointment Info: {json.dumps(appointment_info, indent=2)}")
        
        # Check intent types
        is_appointment = client.is_appointment_intent(message)
        is_cancellation = client.is_cancellation_intent(message)
        print(f"Is Appointment Intent: {is_appointment}")
        print(f"Is Cancellation Intent: {is_cancellation}")
        
        # Get conversation responses
        responses = client.get_conversation_responses(message, "sync_test_user")
        print(f"Bot Responses: {responses}")

async def test_entity_extraction():
    print("\n=== Testing Entity Extraction ===")
    
    rasa_service = RasaService()
    
    test_cases = [
        {
            "message": "Book appointment with Dr. Smith on Monday at 3 PM",
            "expected_entities": ["doctor_name", "date", "time"]
        },
        {
            "message": "I need cardiology consultation next week",
            "expected_entities": ["specialty", "date"]
        },
        {
            "message": "Cancel appointment ID 12345",
            "expected_entities": ["appointment_id"]
        }
    ]
    
    for case in test_cases:
        message = case["message"]
        expected = case["expected_entities"]
        
        print(f"\nMessage: '{message}'")
        print(f"Expected entities: {expected}")
        
        parse_result = await rasa_service.parse_message(message)
        
        if parse_result["success"]:
            entities = parse_result["entities"]
            found_types = [e["entity"] for e in entities]
            print(f"Found entities: {found_types}")
            
            for entity in entities:
                print(f"  - {entity['entity']}: '{entity['value']}' (confidence: {entity.get('confidence', 0):.2f})")
        else:
            print(f"Failed to parse: {parse_result['error']}")

def main():
    print("Starting Rasa Integration Tests")
    print("Make sure Rasa server is running on http://localhost:5005")
    print("=" * 60)
    
    # Test sync client
    test_sync_rasa()
    
    # Test async service
    asyncio.run(test_async_rasa())
    
    # Test entity extraction
    asyncio.run(test_entity_extraction())
    
    print("\n" + "=" * 60)
    print("Tests completed!")

if __name__ == "__main__":
    main()