#!/usr/bin/env python3
"""
Test specific queries that are having issues
"""

def test_query_matching():
    """Test which conditions are being matched"""
    print("🧪 Testing Query Matching Logic")
    print("=" * 50)
    
    def test_condition_matching(text):
        """Test which condition matches for a given text"""
        text_lower = text.lower().strip()
        
        print(f"\n🔍 Testing: '{text}'")
        print(f"   Lowercase: '{text_lower}'")
        
        # Test each condition
        conditions = [
            (["show all doctors", "show all the doctor", "list doctors", "doctors list", "all doctors", "available doctors"], "get_doctors_list()"),
            (["show appointments", "list appointments", "my appointments", "all appointments"], "get_appointments_list()"),
            (["show patients", "list patients", "all patients"], "get_patients_list()"),
            (["show clinics", "list clinics", "all clinics", "departments"], "get_clinics_list()"),
            (["search doctor", "find doctor", "doctor search"], "search_doctors()"),
            (["cardiologist", "heart doctor", "cardiology doctors", "cardiology"], "get_doctors_by_specialty('cardiology')"),
            (["orthopedic", "bone doctor", "orthopedics doctors", "orthopedics"], "get_doctors_by_specialty('orthopedics')"),
        ]
        
        matched = False
        for phrases, action in conditions:
            if any(phrase in text_lower for phrase in phrases):
                print(f"   ✅ MATCHED: {action}")
                print(f"   📋 Matching phrases: {[p for p in phrases if p in text_lower]}")
                matched = True
                break
        
        if not matched:
            print(f"   ❌ NO MATCH: Would go to default/other conditions")
        
        return matched
    
    # Test the problematic queries
    test_queries = [
        "show all doctors",
        "list doctors", 
        "show clinics",
        "list clinics",
        "list the clinics",
        "show patients",
        "list patients",
        "all patients",
        "departments",
        "show appointments"
    ]
    
    for query in test_queries:
        test_condition_matching(query)
    
    print("\n" + "="*50)
    print("✅ Query matching test completed!")

def test_whatsapp_bot_directly():
    """Test the WhatsApp bot methods directly"""
    print("\n🤖 Testing WhatsApp Bot Methods Directly")
    print("=" * 50)
    
    try:
        from services.whatsapp_selenium_db_integrated import WhatsAppBot
        
        bot = WhatsAppBot()
        bot.initialize_database()
        
        test_queries = [
            ("show all doctors", "Should show doctors"),
            ("list clinics", "Should show clinics"),
            ("show patients", "Should show patients"),
            ("list the clinics", "Should show clinics"),
        ]
        
        for query, expected in test_queries:
            print(f"\n📱 Query: '{query}' ({expected})")
            response = bot.process_message_enhanced(query, None)
            
            # Check what type of response we got
            if "All Available Doctors" in response:
                print("   🔍 Result: DOCTORS response")
            elif "Available Clinics" in response or "Departments" in response:
                print("   🔍 Result: CLINICS response")
            elif "Registered Patients" in response:
                print("   🔍 Result: PATIENTS response")
            elif "Appointments" in response:
                print("   🔍 Result: APPOINTMENTS response")
            else:
                print("   🔍 Result: OTHER response")
            
            print(f"   📄 Response preview: {response[:100]}...")
        
        bot.close()
        
    except Exception as e:
        print(f"❌ Error testing bot: {e}")

if __name__ == "__main__":
    print("🏥 Hospital WhatsApp Bot - Specific Query Testing")
    print("=" * 60)
    
    # Test condition matching logic
    test_query_matching()
    
    # Test actual bot responses
    test_whatsapp_bot_directly()
    
    print("\n💡 If 'list clinics' is showing doctors:")
    print("1. Check if there's a condition overlap")
    print("2. Verify the order of conditions")
    print("3. Make sure phrases are specific enough")