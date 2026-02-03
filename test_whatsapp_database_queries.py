#!/usr/bin/env python3
"""
Test WhatsApp database queries without requiring database setup
"""

def test_whatsapp_query_responses():
    """Test WhatsApp bot query response formatting"""
    print("🤖 Testing WhatsApp Bot Database Query Responses")
    print("=" * 60)
    
    # Mock database responses for testing
    mock_doctors = [
        {
            "first_name": "Rajesh", "last_name": "Sharma", 
            "specialty": "cardiology", "consultation_fee": 1000, 
            "phone": "555-1001", "clinic": "Cardiology Department"
        },
        {
            "first_name": "Priya", "last_name": "Patel", 
            "specialty": "orthopedics", "consultation_fee": 800, 
            "phone": "555-1002", "clinic": "Orthopedic Department"
        },
        {
            "first_name": "Amit", "last_name": "Gupta", 
            "specialty": "pediatrics", "consultation_fee": 600, 
            "phone": "555-1003", "clinic": "Pediatric Department"
        }
    ]
    
    def format_doctors_response(doctors, title="👨‍⚕️ **All Available Doctors:**"):
        """Format doctors list response"""
        if not doctors:
            return "❌ No doctors found. Call (555) 123-4567 for assistance."
        
        response = f"{title}\n\n"
        for i, doctor in enumerate(doctors, 1):
            response += f"{i}. **Dr. {doctor['first_name']} {doctor['last_name']}**\n"
            response += f"   🎓 {doctor['specialty'].title()}\n"
            response += f"   💰 Fee: ₹{doctor['consultation_fee']}\n"
            response += f"   📞 {doctor['phone']}\n"
            response += f"   🏥 {doctor['clinic']}\n\n"
        
        response += "💡 **To book:** Call (555) 123-4567 or say 'book appointment'"
        return response
    
    def format_specialty_doctors(doctors, specialty):
        """Format specialty doctors response"""
        specialty_doctors = [d for d in doctors if d['specialty'] == specialty]
        title = f"🏥 **{specialty.title()} Doctors:**"
        return format_doctors_response(specialty_doctors, title)
    
    # Test different query responses
    test_cases = [
        {
            "query": "show all doctors",
            "response": format_doctors_response(mock_doctors)
        },
        {
            "query": "cardiology doctors",
            "response": format_specialty_doctors(mock_doctors, "cardiology")
        },
        {
            "query": "orthopedic doctors", 
            "response": format_specialty_doctors(mock_doctors, "orthopedics")
        },
        {
            "query": "pediatric doctors",
            "response": format_specialty_doctors(mock_doctors, "pediatrics")
        }
    ]
    
    # Display test results
    for i, test in enumerate(test_cases, 1):
        print(f"\n{i}️⃣ **Test Query:** '{test['query']}'")
        print("─" * 50)
        print(test['response'])
        print("\n" + "="*60)
    
    print("\n✅ WhatsApp query response formatting tests completed!")
    
    return True

def show_integration_guide():
    """Show integration guide"""
    print("\n📋 **Integration Guide for Your WhatsApp Bot**")
    print("=" * 60)
    
    print("""
🔧 **What's Been Added:**

1. **New NLU Intents** (nlu.yml):
   - show_doctors, show_appointments, show_patients, etc.

2. **New Actions** (actions.py):
   - action_show_doctors, action_show_appointments, etc.

3. **Database Methods** (database_service_mysql.py):
   - get_all_doctors(), get_doctors_by_specialty(), etc.

4. **WhatsApp Integration** (whatsapp_selenium_working.py):
   - Enhanced message processing with database queries

📱 **Supported WhatsApp Queries:**

✅ "show all doctors" → List all available doctors
✅ "cardiology doctors" → Show heart specialists  
✅ "orthopedic doctors" → Show bone specialists
✅ "pediatric doctors" → Show child specialists
✅ "my appointments" → Show user's appointments
✅ "list clinics" → Show hospital departments
✅ "search doctor smith" → Find specific doctor

🚀 **To Test Your Bot:**

1. **Start your bot:**
   ```
   python main.py
   python run_reminder_scheduler.py
   ```

2. **Send WhatsApp messages:**
   - "show all doctors"
   - "heart doctors" 
   - "my appointments"
   - "list clinics"

3. **Expected Response Format:**
   ```
   👨‍⚕️ **All Available Doctors:**

   1. **Dr. Rajesh Sharma**
      🎓 Cardiology
      💰 Fee: ₹1000
      📞 555-1001

   💡 **To book:** Call (555) 123-4567
   ```

🔍 **If Database Connection Fails:**
   - Bot will show fallback messages
   - Users can still call hospital directly
   - All functionality remains available

💡 **Next Steps:**
   1. Test with your existing database
   2. Add more sample data if needed
   3. Customize response formats
   4. Add more query types as needed
""")

if __name__ == "__main__":
    print("🏥 Hospital WhatsApp Bot - Database Query Testing")
    print("=" * 60)
    
    # Test response formatting
    test_whatsapp_query_responses()
    
    # Show integration guide
    show_integration_guide()
    
    print("\n🎉 **Your WhatsApp bot now supports database queries!**")
    print("\n📞 **Ready to test:**")
    print("1. Run: python main.py")
    print("2. Run: python run_reminder_scheduler.py") 
    print("3. Send: 'show all doctors' via WhatsApp")
    print("4. Enjoy real-time database responses! 🚀")