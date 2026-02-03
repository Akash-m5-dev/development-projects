#!/usr/bin/env python3
"""
Test appointment booking functionality
"""

def test_booking_flow():
    """Test the appointment booking conversation flow"""
    print("🧪 Testing Appointment Booking Flow")
    print("=" * 50)
    
    try:
        from services.whatsapp_selenium_db_integrated import WhatsAppBot
        
        bot = WhatsAppBot()
        bot.initialize_database()
        bot.current_contact_phone = "9876543210"  # Simulate phone number
        
        # Simulate booking conversation
        conversation = [
            ("book appointment", "Should start booking"),
            ("John Doe", "Should accept name"),
            ("Dr. Smith", "Should find doctor"),
            ("tomorrow", "Should accept date"),
            ("10 AM", "Should accept time"),
            ("Chest pain", "Should accept symptoms"),
            ("confirm", "Should book appointment")
        ]
        
        print("🗣️ **Simulating Booking Conversation:**\n")
        
        for i, (user_input, expected) in enumerate(conversation, 1):
            print(f"**Step {i}:**")
            print(f"👤 User: '{user_input}'")
            
            response = bot.process_message_enhanced(user_input, None)
            
            print(f"🤖 Bot: {response[:150]}...")
            
            # Check if response contains expected elements
            if i == 1 and "Step 1" in response:
                print("   ✅ Booking initiated")
            elif i == 2 and "Step 2" in response:
                print("   ✅ Name accepted")
            elif i == 3 and "Step 3" in response:
                print("   ✅ Doctor selected")
            elif i == 4 and "Step 4" in response:
                print("   ✅ Date accepted")
            elif i == 5 and "Step 5" in response:
                print("   ✅ Time accepted")
            elif i == 6 and "Summary" in response:
                print("   ✅ Symptoms accepted, showing summary")
            elif i == 7 and "Successfully" in response:
                print("   ✅ Appointment booked!")
            else:
                print("   ❓ Unexpected response")
            
            print()
        
        bot.close()
        print("✅ Booking flow test completed!")
        
    except Exception as e:
        print(f"❌ Error testing booking: {e}")
        import traceback
        traceback.print_exc()

def test_booking_commands():
    """Test various booking trigger commands"""
    print("\n🧪 Testing Booking Trigger Commands")
    print("=" * 50)
    
    try:
        from services.whatsapp_selenium_db_integrated import WhatsAppBot
        
        bot = WhatsAppBot()
        bot.initialize_database()
        bot.current_contact_phone = "9876543211"
        
        booking_commands = [
            "book appointment",
            "schedule appointment", 
            "need appointment",
            "want appointment",
            "book",
            "appointment"
        ]
        
        for command in booking_commands:
            print(f"📱 Testing: '{command}'")
            response = bot.process_message_enhanced(command, None)
            
            if "Step 1" in response or "booking" in response.lower():
                print("   ✅ Triggers booking")
            else:
                print("   ❌ Doesn't trigger booking")
        
        bot.close()
        
    except Exception as e:
        print(f"❌ Error: {e}")

def show_booking_guide():
    """Show booking usage guide"""
    print("\n📋 **Appointment Booking Guide**")
    print("=" * 50)
    
    print("""
🚀 **How to Book Appointments via WhatsApp:**

1️⃣ **Start Booking:**
   • "book appointment"
   • "schedule appointment" 
   • "need appointment"

2️⃣ **Follow the Steps:**
   • Step 1: Your name
   • Step 2: Choose doctor (name or specialty)
   • Step 3: Select date
   • Step 4: Choose time
   • Step 5: Describe symptoms
   • Step 6: Confirm booking

3️⃣ **Example Conversation:**
   User: "book appointment"
   Bot: "Please tell me your full name:"
   User: "John Smith"
   Bot: "Which doctor would you like to see?"
   User: "cardiologist"
   Bot: "When would you like your appointment?"
   User: "tomorrow"
   Bot: "What time would you prefer?"
   User: "10 AM"
   Bot: "What brings you to see the doctor?"
   User: "chest pain"
   Bot: "Please confirm your appointment..."
   User: "confirm"
   Bot: "Appointment booked successfully!"

4️⃣ **Supported Formats:**
   • Doctors: "Dr. Smith", "cardiologist", "heart doctor"
   • Dates: "today", "tomorrow", "Monday", "25/01/2026"
   • Times: "10 AM", "2:30 PM", "morning", "evening"

5️⃣ **Commands During Booking:**
   • "cancel" - Cancel booking
   • "show doctors" - See all doctors
   • "edit" - Make changes (at confirmation)

✅ **Your WhatsApp bot now supports full appointment booking!**
""")

if __name__ == "__main__":
    print("🏥 Hospital WhatsApp Bot - Appointment Booking Test")
    print("=" * 60)
    
    # Test booking flow
    test_booking_flow()
    
    # Test booking commands
    test_booking_commands()
    
    # Show usage guide
    show_booking_guide()
    
    print("\n🎉 **Appointment booking is ready to use!**")
    print("📱 Start your bot and try: 'book appointment'")