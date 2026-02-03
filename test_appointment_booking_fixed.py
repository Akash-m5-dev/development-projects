#!/usr/bin/env python3
"""
Test appointment booking functionality after fixing database issues
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.database_service_simple import SimpleDatabaseService
from datetime import datetime, date

def test_patient_creation():
    """Test patient creation with required fields"""
    print("🧪 Testing Patient Creation...")
    
    db_service = SimpleDatabaseService()
    
    if not db_service.connection:
        print("❌ Database connection failed")
        return False
    
    # Test patient data with unique phone
    import time
    unique_phone = f'+1-555-TEST-{int(time.time() % 10000)}'
    
    patient_data = {
        'first_name': 'John',
        'last_name': 'Doe',
        'phone': unique_phone
    }
    
    try:
        patient_id = db_service.create_patient(patient_data)
        
        if patient_id:
            print(f"✅ Patient created successfully with ID: {patient_id}")
            
            # Verify patient was created
            patient = db_service.get_patient_by_phone(unique_phone)
            if patient:
                print(f"✅ Patient retrieved: {patient['first_name']} {patient['last_name']}")
                return True
            else:
                print("❌ Patient not found after creation")
                return False
        else:
            print("❌ Patient creation failed")
            return False
            
    except Exception as e:
        print(f"❌ Error testing patient creation: {e}")
        return False
    finally:
        db_service.close()

def test_appointment_creation():
    """Test appointment creation"""
    print("\n🧪 Testing Appointment Creation...")
    
    db_service = SimpleDatabaseService()
    
    if not db_service.connection:
        print("❌ Database connection failed")
        return False
    
    try:
        # Get a doctor for testing
        doctors = db_service.get_all_doctors(limit=1)
        if not doctors:
            print("❌ No doctors found for testing")
            return False
        
        doctor = doctors[0]
        print(f"📋 Using doctor: Dr. {doctor['first_name']} {doctor['last_name']}")
        
        # Create test patient with unique phone
        import time
        unique_phone = f'+1-555-TEST-{int(time.time() % 10000) + 1}'
        
        patient_data = {
            'first_name': 'Jane',
            'last_name': 'Smith',
            'phone': unique_phone
        }
        
        patient_id = db_service.create_patient(patient_data)
        if not patient_id:
            print("❌ Failed to create test patient")
            return False
        
        print(f"✅ Test patient created with ID: {patient_id}")
        
        # Create appointment
        from datetime import date
        appointment_data = {
            'patient_id': patient_id,
            'doctor_id': doctor['id'],
            'appointment_date': date.today(),
            'appointment_time': '10:00 AM',
            'symptoms': 'Test booking via WhatsApp',
            'status': 'SCHEDULED'
        }
        
        appointment_id = db_service.create_appointment(appointment_data)
        
        if appointment_id:
            print(f"✅ Appointment created successfully with ID: {appointment_id}")
            
            # Verify appointment
            appointments = db_service.get_patient_appointments(patient_id)
            if appointments:
                apt = appointments[0]
                apt_date = apt['appointment_date'].strftime("%Y-%m-%d %H:%M")
                print(f"✅ Appointment verified: {apt_date}")
                return True
            else:
                print("❌ Appointment not found after creation")
                return False
        else:
            print("❌ Appointment creation failed")
            return False
            
    except Exception as e:
        print(f"❌ Error testing appointment creation: {e}")
        return False
    finally:
        db_service.close()

def test_booking_flow_simulation():
    """Simulate the complete booking flow"""
    print("\n🧪 Testing Complete Booking Flow...")
    
    db_service = SimpleDatabaseService()
    
    if not db_service.connection:
        print("❌ Database connection failed")
        return False
    
    try:
        # Test doctor search
        doctors = db_service.get_all_doctors(limit=3)
        print(f"✅ Found {len(doctors)} doctors")
        
        # Test doctor by name search
        if doctors:
            doctor_name = doctors[0]['first_name']
            found_doctor = db_service.get_doctor_by_name(doctor_name)
            if found_doctor:
                print(f"✅ Doctor search by name works: Dr. {found_doctor['first_name']} {found_doctor['last_name']}")
            else:
                print("❌ Doctor search by name failed")
        
        # Test specialty search
        cardio_doctors = db_service.get_doctors_by_specialty('CARDIOLOGY')
        print(f"✅ Found {len(cardio_doctors)} cardiology doctors")
        
        # Test clinics
        clinics = db_service.get_all_clinics()
        print(f"✅ Found {len(clinics)} clinics")
        
        return True
        
    except Exception as e:
        print(f"❌ Error in booking flow test: {e}")
        return False
    finally:
        db_service.close()

def main():
    print("🏥 Hospital WhatsApp Bot - Appointment Booking Test")
    print("=" * 55)
    
    # Run tests
    tests = [
        test_patient_creation,
        test_appointment_creation,
        test_booking_flow_simulation
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("📊 Test Results:")
    print(f"✅ Passed: {passed}/{total}")
    print(f"❌ Failed: {total - passed}/{total}")
    
    if passed == total:
        print("\n🎉 All tests passed! Appointment booking should work correctly.")
        print("\n💡 To test with WhatsApp bot:")
        print("   1. Run: python services/whatsapp_selenium_db_integrated.py")
        print("   2. Scan QR code and open a chat")
        print("   3. Type: 'book appointment'")
        print("   4. Follow the booking steps")
    else:
        print("\n❌ Some tests failed. Please check the database configuration.")

if __name__ == "__main__":
    main()