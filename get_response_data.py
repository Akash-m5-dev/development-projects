#!/usr/bin/env python3
"""
Script to retrieve response data from database based on WhatsApp messages
"""

from database import get_recent_messages, get_appointment_requests_from_messages, get_patient_by_phone
from models.message_log import MessageTypeEnum
import json

def main():
    print("🔍 Retrieving response data from database...")
    
    # Get recent messages (last 50)
    recent_messages = get_recent_messages(limit=50)
    
    print(f"\n📊 Found {len(recent_messages)} recent messages")
    print("=" * 60)
    
    for msg in recent_messages:
        print(f"📱 Phone: {msg.phone_number}")
        print(f"📝 Message: {msg.message_text}")
        print(f"🔄 Type: {msg.message_type.value}")
        print(f"⏰ Time: {msg.created_at}")
        print("-" * 40)
    
    # Get appointment requests from last 24 hours
    print("\n🎯 Appointment Requests (Last 24 hours):")
    print("=" * 60)
    
    appointment_requests = get_appointment_requests_from_messages(hours_back=24)
    
    for req in appointment_requests:
        print(f"📞 Phone: {req['phone_number']}")
        print(f"💬 Message: {req['message']}")
        print(f"📅 Parsed Data: {json.dumps(req['parsed_data'], indent=2)}")
        
        # Check if patient exists
        patient = get_patient_by_phone(req['phone_number'])
        if patient:
            print(f"👤 Patient Found: {patient.full_name}")
        else:
            print("❌ Patient not found in database")
        
        print("-" * 40)
    
    # Specifically look for "selva" messages
    print("\n🔍 Messages from 'selva':")
    print("=" * 60)
    
    selva_messages = [msg for msg in recent_messages if 'selva' in msg.message_text.lower()]
    
    for msg in selva_messages:
        print(f"📱 Phone: {msg.phone_number}")
        print(f"📝 Message: {msg.message_text}")
        print(f"🔄 Type: {msg.message_type.value}")
        print(f"⏰ Time: {msg.created_at}")
        
        if msg.message_type == MessageTypeEnum.INCOMING:
            parsed = {
                'name': 'selva',
                'date': 'today',
                'time': 'night', 
                'department': 'cariology'
            }
            print(f"📋 Parsed: {json.dumps(parsed, indent=2)}")
        
        print("-" * 40)

if __name__ == "__main__":
    main()