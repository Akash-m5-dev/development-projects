#!/usr/bin/env python3
"""
Test the database service directly
"""

def test_database_service():
    """Test the database service methods"""
    print("🧪 Testing Database Service Methods")
    print("=" * 50)
    
    try:
        from services.database_service_mysql import DatabaseService
        
        print("1️⃣ Initializing database service...")
        db_service = DatabaseService()
        print("✅ Database service initialized")
        
        print("\n2️⃣ Testing get_all_doctors()...")
        doctors = db_service.get_all_doctors(limit=5)
        
        if doctors:
            print(f"✅ Found {len(doctors)} doctors:")
            for doctor in doctors:
                print(f"   👨‍⚕️ Dr. {doctor.first_name} {doctor.last_name} - {doctor.specialty.value}")
        else:
            print("❌ No doctors returned from database service")
        
        print("\n3️⃣ Testing get_doctors_by_specialty('cardiology')...")
        cardio_doctors = db_service.get_doctors_by_specialty("cardiology")
        
        if cardio_doctors:
            print(f"✅ Found {len(cardio_doctors)} cardiology doctors:")
            for doctor in cardio_doctors:
                print(f"   ❤️ Dr. {doctor.first_name} {doctor.last_name}")
        else:
            print("❌ No cardiology doctors found")
        
        print("\n4️⃣ Testing get_all_clinics()...")
        clinics = db_service.get_all_clinics()
        
        if clinics:
            print(f"✅ Found {len(clinics)} clinics:")
            for clinic in clinics:
                print(f"   🏥 {clinic.name}")
        else:
            print("❌ No clinics found")
        
        db_service.close()
        print("\n✅ Database service test completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Database service test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_whatsapp_bot_methods():
    """Test WhatsApp bot database methods"""
    print("\n🤖 Testing WhatsApp Bot Database Methods")
    print("=" * 50)
    
    try:
        from services.whatsapp_selenium_db_integrated import WhatsAppBot
        
        print("1️⃣ Creating WhatsApp bot instance...")
        bot = WhatsAppBot()
        
        print("2️⃣ Initializing database...")
        db_connected = bot.initialize_database()
        
        if db_connected:
            print("✅ Database initialized successfully")
            
            print("\n3️⃣ Testing get_doctors_list()...")
            response = bot.get_doctors_list()
            print("📱 WhatsApp Response:")
            print("-" * 30)
            print(response[:200] + "..." if len(response) > 200 else response)
            print("-" * 30)
            
            if "Unable to fetch" in response:
                print("❌ Bot is returning error message")
            else:
                print("✅ Bot is returning doctor data")
        else:
            print("❌ Database initialization failed")
        
        bot.close()
        return db_connected
        
    except Exception as e:
        print(f"❌ WhatsApp bot test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🏥 Hospital Database Service - Direct Testing")
    print("=" * 60)
    
    # Test database service
    service_works = test_database_service()
    
    # Test WhatsApp bot methods
    bot_works = test_whatsapp_bot_methods()
    
    print("\n" + "="*60)
    print("📋 Test Results:")
    print(f"   Database Service: {'✅ Working' if service_works else '❌ Failed'}")
    print(f"   WhatsApp Bot: {'✅ Working' if bot_works else '❌ Failed'}")
    
    if service_works and bot_works:
        print("\n🎉 Everything is working!")
        print("✅ Your WhatsApp bot should show doctors data")
    else:
        print("\n❌ Issues found - check error messages above")