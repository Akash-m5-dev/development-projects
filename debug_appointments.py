#!/usr/bin/env python3
"""
Debug appointments query issue
"""

def debug_appointments_condition():
    """Debug the appointments condition step by step"""
    print("🔍 Debugging Appointments Condition")
    print("=" * 50)
    
    text = "show appointments"
    text_lower = text.lower().strip()
    
    print(f"Original text: '{text}'")
    print(f"Lowercase text: '{text_lower}'")
    
    # Check each part of the condition
    has_appointment = "appointment" in text_lower
    has_appointments = "appointments" in text_lower
    has_show = "show" in text_lower
    has_list = "list" in text_lower
    has_my = "my" in text_lower
    has_all = "all" in text_lower
    
    has_doctor = "doctor" in text_lower
    has_clinic = "clinic" in text_lower
    has_patient = "patient" in text_lower
    
    print(f"\nCondition checks:")
    print(f"  'appointment' in text: {has_appointment}")
    print(f"  'appointments' in text: {has_appointments}")
    print(f"  has show/list/my/all: {has_show or has_list or has_my or has_all}")
    print(f"  has doctor/clinic/patient: {has_doctor or has_clinic or has_patient}")
    
    # Test the actual condition
    condition1 = ("appointment" in text_lower or "appointments" in text_lower)
    condition2 = (any(word in text_lower for word in ["show", "list", "my", "all"]) or 
                  not any(word in text_lower for word in ["doctor", "clinic", "patient"]))
    
    print(f"\nCondition parts:")
    print(f"  Part 1 (has appointment/appointments): {condition1}")
    print(f"  Part 2 (has trigger words OR no exclusions): {condition2}")
    print(f"  Final result: {condition1 and condition2}")
    
    if condition1 and condition2:
        print("✅ Should match appointments!")
    else:
        print("❌ Won't match appointments")

def test_actual_bot_debug():
    """Test with actual bot and debug"""
    print("\n🤖 Testing Actual Bot with Debug")
    print("=" * 50)
    
    try:
        from services.whatsapp_selenium_db_integrated import WhatsAppBot
        
        bot = WhatsAppBot()
        bot.initialize_database()
        
        # Test the specific query
        query = "show appointments"
        print(f"Testing query: '{query}'")
        
        # Call the method directly
        response = bot.process_message_enhanced(query, None)
        print(f"Response: {response[:100]}...")
        
        # Check what type of response
        if "Appointments" in response:
            print("✅ Got appointments response")
        elif "doctors" in response.lower():
            print("❌ Got doctors response instead")
        elif "clinics" in response.lower():
            print("❌ Got clinics response instead")
        elif "patients" in response.lower():
            print("❌ Got patients response instead")
        else:
            print("❌ Got other/default response")
        
        bot.close()
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("🏥 Debug Appointments Query Issue")
    print("=" * 50)
    
    debug_appointments_condition()
    test_actual_bot_debug()