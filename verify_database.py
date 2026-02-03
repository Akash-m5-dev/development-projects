#!/usr/bin/env python3
"""
Verify database data and operations
"""

import os
from datetime import datetime, timedelta
from services.database_service import DatabaseService
from models import Clinic, Doctor, Patient, Appointment
from models.appointment import AppointmentStatusEnum, AppointmentTypeEnum

def check_database_file():
    """Check if database file exists"""
    print("🗄️ Checking Database File")
    print("=" * 30)
    
    db_file = "hospital.db"
    if os.path.exists(db_file):
        size = os.path.getsize(db_file)
        print(f"✅ Database file exists: {db_file}")
        print(f"📊 File size: {size} bytes")
        print(f"📅 Last modified: {datetime.fromtimestamp(os.path.getmtime(db_file))}")
    else:
        print(f"❌ Database file not found: {db_file}")
        print("🔧 Run 'python sample_data.py' to create it")
    
    print()

def check_tables_and_data():
    """Check all tables and their data"""
    print("📋 Checking Database Tables and Data")
    print("=" * 40)
    
    try:
        db_service = DatabaseService()
        db = db_service.db
        
        # Check Clinics
        clinics = db.query(Clinic).all()
        print(f"🏥 Clinics: {len(clinics)} records")
        for clinic in clinics:
            print(f"   • {clinic.name} - {clinic.phone}")
        
        # Check Doctors
        doctors = db.query(Doctor).all()
        print(f"👨‍⚕️ Doctors: {len(doctors)} records")
        for doctor in doctors:
            print(f"   • {doctor.full_name} - {doctor.specialty.value} - ${doctor.consultation_fee}")
        
        # Check Patients
        patients = db.query(Patient).all()
        print(f"👤 Patients: {len(patients)} records")
        for patient in patients:
            print(f"   • {patient.full_name} - {patient.phone} - {patient.whatsapp_number}")
        
        # Check Appointments
        appointments = db.query(Appointment).all()
        print(f"📅 Appointments: {len(appointments)} records")
        for appointment in appointments:
            print(f"   • {appointment.appointment_date} - {appointment.patient.full_name} with {appointment.doctor.full_name}")
            print(f"     Status: {appointment.status.value}, Reminder sent: {appointment.reminder_sent}")
        
        db_service.close()
        
    except Exception as e:
        print(f"❌ Error checking database: {e}")
    
    print()

def test_database_operations():
    """Test database CRUD operations"""
    print("🧪 Testing Database Operations")
    print("=" * 35)
    
    try:
        db_service = DatabaseService()
        
        # Test creating a new patient
        print("Testing CREATE operation...")
        new_patient_data = {
            "first_name": "Test",
            "last_name": "Patient",
            "email": "test.patient@email.com",
            "phone": "+1-555-9999",
            "whatsapp_number": "+1-555-9999",
            "date_of_birth": datetime(1990, 1, 1).date(),
            "gender": "MALE",
            "blood_group": "O_POSITIVE",
            "address": "123 Test Street"
        }
        
        # Check if test patient already exists
        existing_patient = db_service.get_patient_by_phone("+1-555-9999")
        if existing_patient:
            print("✅ Test patient already exists")
            test_patient = existing_patient
        else:
            test_patient = db_service.create_patient(new_patient_data)
            print(f"✅ Created test patient: {test_patient.full_name}")
        
        # Test reading patient
        print("Testing READ operation...")
        found_patient = db_service.get_patient_by_id(test_patient.id)
        if found_patient:
            print(f"✅ Found patient: {found_patient.full_name}")
        else:
            print("❌ Could not find patient")
        
        # Test getting appointments
        print("Testing appointment queries...")
        patient_appointments = db_service.get_patient_appointments(test_patient.id)
        print(f"✅ Patient has {len(patient_appointments)} appointments")
        
        # Test reminder eligibility
        upcoming_appointments = db_service.get_upcoming_appointments_for_reminders(24)
        print(f"✅ Found {len(upcoming_appointments)} appointments needing reminders")
        
        db_service.close()
        
    except Exception as e:
        print(f"❌ Error testing database operations: {e}")
    
    print()

def check_database_integrity():
    """Check database relationships and integrity"""
    print("🔗 Checking Database Relationships")
    print("=" * 35)
    
    try:
        db_service = DatabaseService()
        db = db_service.db
        
        # Check appointments with relationships
        appointments = db.query(Appointment).all()
        
        for appointment in appointments:
            issues = []
            
            if not appointment.patient:
                issues.append("Missing patient")
            if not appointment.doctor:
                issues.append("Missing doctor")
            if not appointment.clinic:
                issues.append("Missing clinic")
            
            if issues:
                print(f"❌ Appointment {appointment.id}: {', '.join(issues)}")
            else:
                print(f"✅ Appointment {appointment.id}: All relationships intact")
        
        db_service.close()
        
    except Exception as e:
        print(f"❌ Error checking database integrity: {e}")
    
    print()

def show_database_schema():
    """Show database schema information"""
    print("📊 Database Schema Information")
    print("=" * 35)
    
    try:
        from database import engine
        from sqlalchemy import inspect
        
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        
        print(f"📋 Tables: {len(tables)}")
        for table in tables:
            columns = inspector.get_columns(table)
            print(f"\n🔹 {table.upper()} ({len(columns)} columns):")
            for column in columns:
                nullable = "NULL" if column['nullable'] else "NOT NULL"
                print(f"   • {column['name']}: {column['type']} {nullable}")
        
    except Exception as e:
        print(f"❌ Error showing schema: {e}")
    
    print()

def create_sample_appointment():
    """Create a sample appointment to test saving"""
    print("➕ Creating Sample Appointment")
    print("=" * 35)
    
    try:
        db_service = DatabaseService()
        db = db_service.db
        
        # Get existing data
        patients = db.query(Patient).all()
        doctors = db.query(Doctor).all()
        clinics = db.query(Clinic).all()
        
        if not patients or not doctors or not clinics:
            print("❌ No sample data found. Run 'python sample_data.py' first.")
            return
        
        # Create new appointment
        new_appointment = Appointment(
            appointment_date=datetime.now() + timedelta(hours=3),
            duration_minutes=30,
            status=AppointmentStatusEnum.SCHEDULED,
            appointment_type=AppointmentTypeEnum.CONSULTATION,
            reason="Database verification test appointment",
            fee_amount=200,
            reminder_sent=False,
            patient_id=patients[0].id,
            doctor_id=doctors[0].id,
            clinic_id=clinics[0].id
        )
        
        db.add(new_appointment)
        db.commit()
        db.refresh(new_appointment)
        
        print(f"✅ Created appointment ID: {new_appointment.id}")
        print(f"📅 Date: {new_appointment.appointment_date}")
        print(f"👤 Patient: {new_appointment.patient.full_name}")
        print(f"👨‍⚕️ Doctor: {new_appointment.doctor.full_name}")
        
        db_service.close()
        
    except Exception as e:
        print(f"❌ Error creating appointment: {e}")
    
    print()

def main():
    """Main verification function"""
    print("🏥 Hospital Database Verification")
    print("=" * 50)
    
    # Check database file
    check_database_file()
    
    # Check tables and data
    check_tables_and_data()
    
    # Test database operations
    test_database_operations()
    
    # Check database integrity
    check_database_integrity()
    
    # Show database schema
    show_database_schema()
    
    # Create sample appointment
    create_sample_appointment()
    
    print("🎯 Database verification completed!")
    print("📋 Check the results above for any issues")
    
    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()