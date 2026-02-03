#!/usr/bin/env python3
"""
Test script for database queries functionality
"""

from services.database_service_mysql import DatabaseService
from models.doctor import SpecialtyEnum
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_database_queries():
    """Test all database query functions"""
    print("🧪 Testing Database Query Functions")
    print("=" * 50)
    
    try:
        # Initialize database service
        db_service = DatabaseService()
        print("✅ Database connection established")
        
        # Test 1: Get all doctors
        print("\n1️⃣ Testing: Get All Doctors")
        doctors = db_service.get_all_doctors(limit=5)
        if doctors:
            print(f"✅ Found {len(doctors)} doctors:")
            for doctor in doctors:
                print(f"   - Dr. {doctor.first_name} {doctor.last_name} ({doctor.specialty.value})")
        else:
            print("❌ No doctors found")
        
        # Test 2: Get doctors by specialty
        print("\n2️⃣ Testing: Get Doctors by Specialty (Cardiology)")
        cardio_doctors = db_service.get_doctors_by_specialty("cardiology")
        if cardio_doctors:
            print(f"✅ Found {len(cardio_doctors)} cardiology doctors:")
            for doctor in cardio_doctors:
                print(f"   - Dr. {doctor.first_name} {doctor.last_name}")
        else:
            print("❌ No cardiology doctors found")
        
        # Test 3: Search doctors by name
        print("\n3️⃣ Testing: Search Doctors by Name")
        if doctors:
            search_name = doctors[0].first_name
            search_results = db_service.search_doctors_by_name(search_name)
            if search_results:
                print(f"✅ Found {len(search_results)} doctors matching '{search_name}':")
                for doctor in search_results:
                    print(f"   - Dr. {doctor.first_name} {doctor.last_name}")
            else:
                print(f"❌ No doctors found matching '{search_name}'")
        
        # Test 4: Get all patients
        print("\n4️⃣ Testing: Get All Patients")
        patients = db_service.get_all_patients(limit=5)
        if patients:
            print(f"✅ Found {len(patients)} patients:")
            for patient in patients:
                print(f"   - {patient.first_name} {patient.last_name} ({patient.phone})")
        else:
            print("❌ No patients found")
        
        # Test 5: Get all clinics
        print("\n5️⃣ Testing: Get All Clinics")
        clinics = db_service.get_all_clinics()
        if clinics:
            print(f"✅ Found {len(clinics)} clinics:")
            for clinic in clinics:
                print(f"   - {clinic.name} ({clinic.address})")
        else:
            print("❌ No clinics found")
        
        # Test 6: Get recent appointments
        print("\n6️⃣ Testing: Get Recent Appointments")
        appointments = db_service.get_recent_appointments(limit=5)
        if appointments:
            print(f"✅ Found {len(appointments)} recent appointments:")
            for apt in appointments:
                print(f"   - {apt.patient.first_name} with Dr. {apt.doctor.first_name} on {apt.appointment_date.strftime('%Y-%m-%d')}")
        else:
            print("❌ No appointments found")
        
        # Test 7: Get patient by phone (simulate WhatsApp query)
        print("\n7️⃣ Testing: Get Patient by Phone")
        if patients:
            test_phone = patients[0].phone
            patient = db_service.get_patient_by_phone(test_phone)
            if patient:
                print(f"✅ Found patient: {patient.first_name} {patient.last_name}")
                
                # Test patient appointments
                patient_appointments = db_service.get_patient_appointments(patient.id)
                if patient_appointments:
                    print(f"   - Has {len(patient_appointments)} appointments")
                else:
                    print("   - No appointments found")
            else:
                print(f"❌ No patient found with phone {test_phone}")
        
        db_service.close()
        print("\n✅ All database query tests completed!")
        
    except Exception as e:
        print(f"\n❌ Database test failed: {e}")
        logger.error(f"Database test error: {e}")

def test_whatsapp_responses():
    """Test WhatsApp bot responses with database queries"""
    print("\n🤖 Testing WhatsApp Bot Database Responses")
    print("=" * 50)
    
    try:
        from services.whatsapp_selenium_working import WhatsAppBot
        
        bot = WhatsAppBot()
        bot.initialize_database()
        
        # Test queries
        test_queries = [
            "show all doctors",
            "list doctors",
            "cardiology doctors",
            "show appointments",
            "list clinics",
            "search doctor smith",
            "heart doctors",
            "skin doctors"
        ]
        
        print("Testing bot responses:")
        for query in test_queries:
            print(f"\n📱 Query: '{query}'")
            response = bot.process_message_enhanced(query, None)
            print(f"🤖 Response: {response[:200]}...")
        
        bot.close()
        print("\n✅ WhatsApp bot response tests completed!")
        
    except Exception as e:
        print(f"\n❌ WhatsApp bot test failed: {e}")
        logger.error(f"WhatsApp bot test error: {e}")

if __name__ == "__main__":
    print("🏥 Hospital WhatsApp Bot - Database Query Testing")
    print("=" * 60)
    
    # Test database queries
    test_database_queries()
    
    # Test WhatsApp bot responses
    test_whatsapp_responses()
    
    print("\n🎉 Testing completed!")
    print("\n💡 To test with real WhatsApp:")
    print("1. Run: python main.py")
    print("2. Run: python run_reminder_scheduler.py")
    print("3. Send messages like:")
    print("   - 'show all doctors'")
    print("   - 'cardiology doctors'")
    print("   - 'my appointments'")
    print("   - 'list clinics'")