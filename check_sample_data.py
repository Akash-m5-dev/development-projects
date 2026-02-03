#!/usr/bin/env python3
"""
Check if sample data exists in database
"""

import pymysql
import os
from dotenv import load_dotenv

load_dotenv()

def check_sample_data():
    """Check if sample data exists"""
    print("🔍 Checking Sample Data in Database")
    print("=" * 50)
    
    host = os.getenv("MYSQL_HOST", "127.0.0.1")
    port = int(os.getenv("MYSQL_PORT", "3306"))
    user = os.getenv("MYSQL_USER", "root")
    password = os.getenv("MYSQL_PASSWORD", "")
    database = os.getenv("MYSQL_DATABASE", "hospital_appointment_system")
    
    try:
        connection = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=database
        )
        
        cursor = connection.cursor()
        
        # Check doctors
        print("1️⃣ Checking doctors table...")
        cursor.execute("SELECT COUNT(*) FROM doctors")
        doctor_count = cursor.fetchone()[0]
        print(f"   📊 Found {doctor_count} doctors")
        
        if doctor_count > 0:
            cursor.execute("SELECT first_name, last_name, specialty FROM doctors LIMIT 3")
            doctors = cursor.fetchall()
            for doctor in doctors:
                print(f"   👨‍⚕️ Dr. {doctor[0]} {doctor[1]} - {doctor[2]}")
        
        # Check patients
        print("\n2️⃣ Checking patients table...")
        cursor.execute("SELECT COUNT(*) FROM patients")
        patient_count = cursor.fetchone()[0]
        print(f"   📊 Found {patient_count} patients")
        
        # Check clinics
        print("\n3️⃣ Checking clinics table...")
        cursor.execute("SELECT COUNT(*) FROM clinics")
        clinic_count = cursor.fetchone()[0]
        print(f"   📊 Found {clinic_count} clinics")
        
        if clinic_count > 0:
            cursor.execute("SELECT name FROM clinics LIMIT 3")
            clinics = cursor.fetchall()
            for clinic in clinics:
                print(f"   🏥 {clinic[0]}")
        
        # Check appointments
        print("\n4️⃣ Checking appointments table...")
        cursor.execute("SELECT COUNT(*) FROM appointments")
        appointment_count = cursor.fetchone()[0]
        print(f"   📊 Found {appointment_count} appointments")
        
        connection.close()
        
        # Summary
        print(f"\n📋 Database Summary:")
        print(f"   👨‍⚕️ Doctors: {doctor_count}")
        print(f"   👥 Patients: {patient_count}")
        print(f"   🏥 Clinics: {clinic_count}")
        print(f"   📅 Appointments: {appointment_count}")
        
        if doctor_count == 0:
            print(f"\n❌ No sample data found!")
            print(f"💡 Run this to add sample data:")
            print(f"   python setup_sample_data_for_queries.py")
            return False
        else:
            print(f"\n✅ Sample data exists!")
            return True
            
    except Exception as e:
        print(f"❌ Error checking data: {e}")
        return False

if __name__ == "__main__":
    print("🏥 Hospital Database - Sample Data Check")
    print("=" * 50)
    
    has_data = check_sample_data()
    
    if has_data:
        print("\n🎉 Database has sample data!")
        print("✅ WhatsApp bot should be able to show doctors")
        print("\n🚀 Test your bot:")
        print("1. Run: python services/whatsapp_selenium_db_integrated.py")
        print("2. Send: 'show all doctors' in WhatsApp")
    else:
        print("\n❌ Database is empty")
        print("🔧 Add sample data first:")
        print("   python setup_sample_data_for_queries.py")