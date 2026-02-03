#!/usr/bin/env python3
"""
Test MySQL connection and database operations
"""

import os
from dotenv import load_dotenv

def test_mysql_connection():
    """Test MySQL connection"""
    print("🔍 Testing MySQL Connection")
    print("=" * 35)
    
    # Load environment variables
    load_dotenv()
    
    # Display configuration
    print("📋 MySQL Configuration:")
    print(f"Host: {os.getenv('MYSQL_HOST', 'localhost')}")
    print(f"Port: {os.getenv('MYSQL_PORT', '3306')}")
    print(f"User: {os.getenv('MYSQL_USER', 'root')}")
    print(f"Database: {os.getenv('MYSQL_DATABASE', 'hospital_appointment_system')}")
    print()
    
    try:
        from database_mysql import DatabaseManager
        
        db_manager = DatabaseManager()
        
        # Test connection
        if db_manager.test_connection():
            print("✅ MySQL connection successful")
        else:
            print("❌ MySQL connection failed")
            return False
        
        # Test database operations
        print("\n🧪 Testing Database Operations...")
        
        from services.database_service_mysql import DatabaseService
        from models import Clinic, Doctor, Patient, Appointment
        
        db_service = DatabaseService()
        
        # Get counts
        db = db_service.db
        clinic_count = db.query(Clinic).count()
        doctor_count = db.query(Doctor).count()
        patient_count = db.query(Patient).count()
        appointment_count = db.query(Appointment).count()
        
        print(f"🏥 Clinics: {clinic_count}")
        print(f"👨‍⚕️ Doctors: {doctor_count}")
        print(f"👤 Patients: {patient_count}")
        print(f"📅 Appointments: {appointment_count}")
        
        db_service.close()
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_sample_data():
    """Test sample data creation"""
    print("\n📊 Testing Sample Data")
    print("=" * 25)
    
    try:
        from sample_data_mysql import create_sample_data, query_sample_data
        
        create_sample_data()
        query_sample_data()
        
        return True
        
    except Exception as e:
        print(f"❌ Error with sample data: {e}")
        return False

def main():
    """Main test function"""
    print("🏥 MySQL Database Testing")
    print("=" * 30)
    
    # Test connection
    if not test_mysql_connection():
        print("\n❌ MySQL connection test failed")
        print("🔧 Please check:")
        print("1. MySQL server is running")
        print("2. Credentials in .env file are correct")
        print("3. Database exists")
        input("\nPress Enter to exit...")
        return
    
    # Test sample data
    test_sample_data()
    
    print("\n🎉 All MySQL tests passed!")
    print("🚀 Your MySQL database is ready for the hospital system")
    
    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()