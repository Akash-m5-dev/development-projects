#!/usr/bin/env python3
"""
Test script to verify all API endpoints are working
Alternative to Postman for quick testing
"""

import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8000"

def test_health_endpoints():
    """Test system health endpoints"""
    print("🏥 Testing System Health Endpoints")
    print("=" * 40)
    
    endpoints = [
        ("/", "Root endpoint"),
        ("/health", "Health check"),
        ("/status", "System status")
    ]
    
    for endpoint, description in endpoints:
        try:
            response = requests.get(f"{BASE_URL}{endpoint}")
            if response.status_code == 200:
                print(f"✅ {description}: {response.json()}")
            else:
                print(f"❌ {description}: Status {response.status_code}")
        except Exception as e:
            print(f"❌ {description}: Error - {e}")
    
    print()

def test_whatsapp_endpoints():
    """Test WhatsApp integration endpoints"""
    print("📱 Testing WhatsApp Endpoints")
    print("=" * 40)
    
    # Test send message
    try:
        send_data = {
            "phone": "+1-555-1001",
            "message": "Test message from API",
            "success": True
        }
        response = requests.post(f"{BASE_URL}/api/whatsapp/send", json=send_data)
        if response.status_code == 200:
            print(f"✅ Send message: {response.json()}")
        else:
            print(f"❌ Send message: Status {response.status_code}")
    except Exception as e:
        print(f"❌ Send message: Error - {e}")
    
    # Test process message
    try:
        process_data = {
            "phone": "+1-555-1001",
            "message": "I want to book an appointment",
            "timestamp": datetime.now().isoformat(),
            "message_type": "text"
        }
        response = requests.post(f"{BASE_URL}/api/whatsapp/process", json=process_data)
        if response.status_code == 200:
            print(f"✅ Process message: {response.json()}")
        else:
            print(f"❌ Process message: Status {response.status_code}")
    except Exception as e:
        print(f"❌ Process message: Error - {e}")
    
    # Test get messages
    try:
        response = requests.get(f"{BASE_URL}/api/whatsapp/messages")
        if response.status_code == 200:
            print(f"✅ Get messages: {response.json()}")
        else:
            print(f"❌ Get messages: Status {response.status_code}")
    except Exception as e:
        print(f"❌ Get messages: Error - {e}")
    
    # Test webhook verification
    try:
        params = {
            "hub.mode": "subscribe",
            "hub.verify_token": "hospital_bot_token_123",
            "hub.challenge": "12345"
        }
        response = requests.get(f"{BASE_URL}/api/whatsapp/webhook", params=params)
        if response.status_code == 200:
            print(f"✅ Webhook verification: {response.text}")
        else:
            print(f"❌ Webhook verification: Status {response.status_code}")
    except Exception as e:
        print(f"❌ Webhook verification: Error - {e}")
    
    print()

def test_message_scenarios():
    """Test different message scenarios"""
    print("💬 Testing Message Scenarios")
    print("=" * 40)
    
    scenarios = [
        ("Book appointment", "I want to book an appointment with Dr. Smith for tomorrow at 2 PM"),
        ("Cancel appointment", "I need to cancel my appointment for tomorrow"),
        ("Reschedule appointment", "Can I reschedule my appointment to next week?"),
        ("General inquiry", "What are your hospital hours?"),
        ("Emergency", "This is an emergency, I need help"),
        ("Doctor info", "Tell me about Dr. Johnson")
    ]
    
    for scenario_name, message in scenarios:
        try:
            data = {
                "phone": "+1-555-1001",
                "message": message,
                "timestamp": datetime.now().isoformat(),
                "message_type": "text"
            }
            response = requests.post(f"{BASE_URL}/api/whatsapp/process", json=data)
            if response.status_code == 200:
                print(f"✅ {scenario_name}: {response.json()}")
            else:
                print(f"❌ {scenario_name}: Status {response.status_code}")
        except Exception as e:
            print(f"❌ {scenario_name}: Error - {e}")
    
    print()

def test_webhook_payload():
    """Test webhook with realistic WhatsApp payload"""
    print("🔗 Testing Webhook Payload")
    print("=" * 40)
    
    webhook_payload = {
        "object": "whatsapp_business_account",
        "entry": [
            {
                "id": "WHATSAPP_BUSINESS_ACCOUNT_ID",
                "changes": [
                    {
                        "value": {
                            "messaging_product": "whatsapp",
                            "metadata": {
                                "display_phone_number": "15550123456",
                                "phone_number_id": "PHONE_NUMBER_ID"
                            },
                            "messages": [
                                {
                                    "from": "+1-555-1001",
                                    "id": "wamid.ID",
                                    "timestamp": "1234567890",
                                    "text": {
                                        "body": "I need to book an appointment"
                                    },
                                    "type": "text"
                                }
                            ]
                        },
                        "field": "messages"
                    }
                ]
            }
        ]
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/whatsapp/webhook", json=webhook_payload)
        if response.status_code == 200:
            print(f"✅ Webhook payload: {response.json()}")
        else:
            print(f"❌ Webhook payload: Status {response.status_code}")
    except Exception as e:
        print(f"❌ Webhook payload: Error - {e}")
    
    print()

def test_reminder_message():
    """Test sending a reminder message"""
    print("⏰ Testing Reminder Message")
    print("=" * 40)
    
    reminder_message = """🏥 APPOINTMENT REMINDER

Hello John!

You have an upcoming appointment:

📅 Date: January 12, 2024
🕐 Time: 02:00 PM
👨‍⚕️ Doctor: Dr. John Smith
🏥 Clinic: City General Hospital
📍 Address: 123 Main Street, Downtown

Please arrive 15 minutes early for check-in.

To reschedule or cancel, please call us at +1-555-0123

Thank you!"""
    
    try:
        data = {
            "phone": "+1-555-1001",
            "message": reminder_message,
            "success": True
        }
        response = requests.post(f"{BASE_URL}/api/whatsapp/send", json=data)
        if response.status_code == 200:
            print(f"✅ Reminder message: {response.json()}")
        else:
            print(f"❌ Reminder message: Status {response.status_code}")
    except Exception as e:
        print(f"❌ Reminder message: Error - {e}")
    
    print()

def main():
    """Main testing function"""
    print("🧪 Hospital API Endpoint Testing")
    print("=" * 50)
    print("Make sure the API server is running: python main_simple.py")
    print("=" * 50)
    print()
    
    # Test all endpoints
    test_health_endpoints()
    test_whatsapp_endpoints()
    test_message_scenarios()
    test_webhook_payload()
    test_reminder_message()
    
    print("🎯 Testing completed!")
    print("📋 Check the results above for any failed tests")
    print("🔧 If tests fail, ensure the API server is running")
    
    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()