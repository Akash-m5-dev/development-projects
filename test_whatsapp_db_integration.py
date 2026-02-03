#!/usr/bin/env python3
"""
Test WhatsApp Bot Database Integration
"""

from services.whatsapp_selenium_db_integrated import WhatsAppBot
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_database_connection():
    """Test database connection"""
    print("🔧 Testing Database Connection...")
    
    bot = WhatsAppBot()
    
    if bot.initialize_database():
        print("✅ Database connection successful!")
        
        # Test patient lookup
        try:
            if bot.db_service:
                # Try to find a patient (this will return None if no patients exist)
                patient = bot.db_service.get_patient_by_phone("1234567890")
                if patient:
                    print(f"✅ Found patient: {patient.first_name} {patient.last_name}")
                else:
                    print("ℹ️ No patient found with test phone number (this is normal)")
                
                # Test message processing
                print("\n🧪 Testing Message Processing...")
                
                # Test without patient
                response1 = bot.process_message_enhanced("hello", None)
                print(f"Response (no patient): {response1}")
                
                # Test with mock patient data
                class MockPatient:
                    def __init__(self):
                        self.first_name = "John"
                        self.last_name = "Doe"
                        self.id = 1
                
                mock_patient = MockPatient()
                response2 = bot.process_message_enhanced("hello", mock_patient)
                print(f"Response (with patient): {response2}")
                
                print("✅ Message processing test successful!")
                
        except Exception as e:
            print(f"❌ Database test error: {e}")
        
        bot.db_service.close()
    else:
        print("❌ Database connection failed!")

def main():
    print("🏥 WhatsApp Bot Database Integration Test")
    print("=" * 50)
    
    test_database_connection()
    
    print("\n" + "=" * 50)
    print("🚀 To run the full bot with database:")
    print("python services/whatsapp_selenium_db_integrated.py")

if __name__ == "__main__":
    main()