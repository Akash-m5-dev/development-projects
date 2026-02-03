#!/usr/bin/env python3
"""
Test flexible query matching
"""

def test_flexible_matching():
    """Test the new flexible matching logic"""
    print("🧪 Testing Flexible Query Matching")
    print("=" * 50)
    
    def test_flexible_condition(text):
        """Test the flexible matching conditions"""
        text_lower = text.lower().strip()
        
        print(f"\n🔍 Testing: '{text}'")
        
        # Test each flexible condition
        if (("doctor" in text_lower and any(word in text_lower for word in ["show", "list", "all", "available"])) and 
            not any(word in text_lower for word in ["clinic", "patient", "appointment"])):
            print("   ✅ MATCHED: get_doctors_list()")
            return "doctors"
        
        elif (("appointment" in text_lower and any(word in text_lower for word in ["show", "list", "my", "all"])) and
              not any(word in text_lower for word in ["doctor", "clinic", "patient"])):
            print("   ✅ MATCHED: get_appointments_list()")
            return "appointments"
        
        elif (("patient" in text_lower and any(word in text_lower for word in ["show", "list", "all"])) and
              not any(word in text_lower for word in ["doctor", "clinic", "appointment"])):
            print("   ✅ MATCHED: get_patients_list()")
            return "patients"
        
        elif (("clinic" in text_lower or "department" in text_lower) and 
              any(word in text_lower for word in ["show", "list", "all"]) and
              not any(word in text_lower for word in ["doctor", "patient", "appointment"])):
            print("   ✅ MATCHED: get_clinics_list()")
            return "clinics"
        
        else:
            print("   ❌ NO MATCH: Would go to other conditions")
            return "none"
    
    # Test various query formats
    test_queries = [
        # Doctor queries
        "show all doctors",
        "list doctors", 
        "show me the doctors",
        "all available doctors",
        "doctors list",
        
        # Clinic queries
        "show clinics",
        "list clinics",
        "list the clinics",
        "show all clinics",
        "all departments",
        "show departments",
        "list departments",
        
        # Patient queries
        "show patients",
        "list patients",
        "list all patients",
        "show me patients",
        
        # Appointment queries
        "show appointments",
        "list appointments",
        "my appointments",
        "all appointments",
        
        # Edge cases that might cause confusion
        "show doctor appointments",  # Should be appointments, not doctors
        "list patient appointments", # Should be appointments, not patients
        "clinic doctors",           # Should be doctors, not clinics
    ]
    
    results = {}
    for query in test_queries:
        result = test_flexible_condition(query)
        results[query] = result
    
    print("\n" + "="*50)
    print("📊 Summary:")
    for category in ["doctors", "clinics", "patients", "appointments", "none"]:
        queries = [q for q, r in results.items() if r == category]
        if queries:
            print(f"\n{category.upper()}:")
            for q in queries:
                print(f"  - {q}")

def test_actual_bot():
    """Test with actual bot"""
    print("\n🤖 Testing with Actual Bot")
    print("=" * 50)
    
    try:
        from services.whatsapp_selenium_db_integrated import WhatsAppBot
        
        bot = WhatsAppBot()
        bot.initialize_database()
        
        test_queries = [
            "show all doctors",
            "list clinics", 
            "list the clinics",
            "show patients",
            "list departments",
            "all doctors",
            "show appointments"
        ]
        
        for query in test_queries:
            print(f"\n📱 '{query}':")
            response = bot.process_message_enhanced(query, None)
            
            if "All Available Doctors" in response:
                print("   ✅ DOCTORS response")
            elif "Available Clinics" in response or "Departments" in response:
                print("   ✅ CLINICS response")
            elif "Registered Patients" in response:
                print("   ✅ PATIENTS response")
            elif "Appointments" in response:
                print("   ✅ APPOINTMENTS response")
            else:
                print("   ❌ OTHER response")
        
        bot.close()
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    print("🏥 Hospital WhatsApp Bot - Flexible Query Testing")
    print("=" * 60)
    
    test_flexible_matching()
    test_actual_bot()
    
    print("\n🎉 Testing completed!")