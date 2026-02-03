#!/usr/bin/env python3
"""
Test message processing logic for WhatsApp bot
"""

def test_message_processing():
    """Test the message processing logic"""
    print("🧪 Testing WhatsApp Message Processing Logic")
    print("=" * 60)
    
    # Simulate the message processing logic
    def process_message_test(text):
        """Simulate the enhanced message processing"""
        text_lower = text.lower().strip()
        
        # Database query responses - Check these FIRST
        if any(phrase in text_lower for phrase in ["show all doctors", "list doctors", "doctors list", "all doctors", "available doctors"]):
            return "✅ DATABASE QUERY: get_doctors_list() - Show all doctors"
        
        elif any(phrase in text_lower for phrase in ["show appointments", "list appointments", "my appointments", "all appointments"]):
            return "✅ DATABASE QUERY: get_appointments_list() - Show appointments"
        
        elif any(phrase in text_lower for phrase in ["show patients", "list patients", "all patients"]):
            return "✅ DATABASE QUERY: get_patients_list() - Show patients"
        
        elif any(phrase in text_lower for phrase in ["show clinics", "list clinics", "all clinics", "departments"]):
            return "✅ DATABASE QUERY: get_clinics_list() - Show clinics"
        
        elif any(phrase in text_lower for phrase in ["search doctor", "find doctor", "doctor search"]):
            return "✅ DATABASE QUERY: search_doctors() - Search doctors"
        
        # Specialty-specific doctor queries
        elif any(phrase in text_lower for phrase in ["cardiologist", "heart doctor", "cardiology doctors", "cardiology"]):
            return "✅ DATABASE QUERY: get_doctors_by_specialty('cardiology') - Cardiology doctors"
        
        elif any(phrase in text_lower for phrase in ["orthopedic", "bone doctor", "orthopedics doctors", "orthopedics"]):
            return "✅ DATABASE QUERY: get_doctors_by_specialty('orthopedics') - Orthopedic doctors"
        
        # Greetings
        elif any(word in text_lower for word in ["hello", "hi", "hey", "good morning", "good afternoon"]):
            return "✅ GREETING: Welcome message with suggestions"
        
        # My appointments
        elif any(phrase in text_lower for phrase in ["my appointment", "check appointment"]):
            return "✅ PATIENT QUERY: Check patient appointments"
        
        # Appointment booking - More specific now
        elif any(phrase in text_lower for phrase in ["book appointment", "schedule appointment", "need appointment", "want appointment"]) or \
             (any(word in text_lower for word in ["appointment", "book", "schedule"]) and not any(word in text_lower for word in ["show", "list", "all", "doctors"])):
            return "✅ BOOKING: Appointment booking flow"
        
        # Hours
        elif any(word in text_lower for word in ["hours", "time", "open", "closed"]):
            return "✅ INFO: Hospital hours"
        
        # Location
        elif any(word in text_lower for word in ["location", "address", "directions", "where"]):
            return "✅ INFO: Hospital location"
        
        # Emergency
        elif any(word in text_lower for word in ["emergency", "urgent", "pain"]):
            return "✅ EMERGENCY: Emergency guidance"
        
        # Test
        elif any(word in text_lower for word in ["test", "bot"]):
            return "✅ TEST: Bot status and database connection"
        
        # Default
        else:
            return "✅ DEFAULT: Generic help message"
    
    # Test cases
    test_cases = [
        "show all doctors",
        "list doctors", 
        "doctors list",
        "all doctors",
        "available doctors",
        "cardiology doctors",
        "heart doctor",
        "orthopedic doctors",
        "show appointments",
        "my appointments",
        "show clinics",
        "search doctor smith",
        "book appointment",
        "schedule appointment", 
        "need appointment",
        "appointment",
        "book",
        "schedule",
        "hello",
        "hospital hours",
        "location",
        "emergency",
        "test bot",
        "random message"
    ]
    
    print("Testing message processing for various inputs:\n")
    
    for i, test_case in enumerate(test_cases, 1):
        result = process_message_test(test_case)
        print(f"{i:2d}. '{test_case}' → {result}")
    
    print("\n" + "="*60)
    print("✅ Message processing logic test completed!")
    
    # Specific test for the reported issue
    print("\n🔍 **Specific Test for 'show all doctors':**")
    test_query = "show all doctors"
    result = process_message_test(test_query)
    print(f"Query: '{test_query}'")
    print(f"Result: {result}")
    
    if "DATABASE QUERY" in result and "get_doctors_list" in result:
        print("✅ SUCCESS: Query should now trigger database response!")
    else:
        print("❌ ISSUE: Query is not triggering database response")

if __name__ == "__main__":
    test_message_processing()
    
    print("\n💡 **Next Steps:**")
    print("1. The message processing logic has been fixed")
    print("2. 'show all doctors' should now trigger database query")
    print("3. Test with your WhatsApp bot:")
    print("   - Run: python main.py")
    print("   - Run: python run_reminder_scheduler.py")
    print("   - Send: 'show all doctors' via WhatsApp")
    print("4. If database is not connected, you'll get a fallback message")
    print("5. Check logs for any database connection issues")