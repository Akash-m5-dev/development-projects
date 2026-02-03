import os
from dotenv import load_dotenv
from sqlalchemy.orm import Session
from database_mysql import get_db_session, create_database, create_tables
from models import Clinic, Doctor, Patient, Appointment
from models.doctor import SpecialtyEnum
from models.patient import GenderEnum, BloodGroupEnum
from models.appointment import AppointmentStatusEnum, AppointmentTypeEnum
from datetime import datetime, date, timedelta
import random

# Load environment variables
load_dotenv()

def create_sample_data():
    """Create sample data in MySQL database"""
    print("🗄️ Creating sample data in MySQL...")
    
    # Ensure database and tables exist
    create_database()
    create_tables()
    
    db = get_db_session()
    
    try:
        # Check if data already exists
        existing_clinics = db.query(Clinic).count()
        if existing_clinics > 0:
            print("ℹ️ Sample data already exists, skipping creation")
            return
        
        # Create clinic
        clinic = Clinic(
            name="City General Hospital",
            address="123 Main Street, Downtown, City 12345",
            phone="+1-555-0123",
            email="info@citygeneralhospital.com",
            website="https://citygeneralhospital.com",
            opening_time=datetime.strptime("08:00", "%H:%M").time(),
            closing_time=datetime.strptime("18:00", "%H:%M").time(),
            emergency_available=True,
            description="Leading healthcare provider in the city"
        )
        db.add(clinic)
        db.commit()
        db.refresh(clinic)
        
        # Create doctors
        doctors_data = [
            {
                "first_name": "John",
                "last_name": "Smith",
                "email": "dr.john.smith@hospital.com",
                "phone": "+1-555-0101",
                "license_number": "MD12345",
                "specialty": SpecialtyEnum.CARDIOLOGY,
                "years_experience": 15,
                "qualification": "MD, FACC",
                "consultation_fee": 200,
                "clinic_id": clinic.id
            },
            {
                "first_name": "Sarah",
                "last_name": "Johnson",
                "email": "dr.sarah.johnson@hospital.com",
                "phone": "+1-555-0102",
                "license_number": "MD12346",
                "specialty": SpecialtyEnum.PEDIATRICS,
                "years_experience": 12,
                "qualification": "MD, FAAP",
                "consultation_fee": 150,
                "clinic_id": clinic.id
            },
            {
                "first_name": "Michael",
                "last_name": "Brown",
                "email": "dr.michael.brown@hospital.com",
                "phone": "+1-555-0103",
                "license_number": "MD12347",
                "specialty": SpecialtyEnum.ORTHOPEDICS,
                "years_experience": 18,
                "qualification": "MD, FAAOS",
                "consultation_fee": 250,
                "clinic_id": clinic.id
            }
        ]
        
        doctors = []
        for doctor_data in doctors_data:
            doctor = Doctor(**doctor_data)
            db.add(doctor)
            doctors.append(doctor)
        
        db.commit()
        
        # Create patients
        patients_data = [
            {
                "first_name": "Alice",
                "last_name": "Wilson",
                "email": "alice.wilson@email.com",
                "phone": "+1-555-1001",
                "whatsapp_number": "+1-555-1001",
                "date_of_birth": date(1985, 3, 15),
                "gender": GenderEnum.FEMALE,
                "blood_group": BloodGroupEnum.A_POSITIVE,
                "address": "456 Oak Avenue, Suburb, City 12346"
            },
            {
                "first_name": "Bob",
                "last_name": "Davis",
                "email": "bob.davis@email.com",
                "phone": "+1-555-1002",
                "whatsapp_number": "+1-555-1002",
                "date_of_birth": date(1978, 7, 22),
                "gender": GenderEnum.MALE,
                "blood_group": BloodGroupEnum.O_NEGATIVE,
                "address": "789 Pine Street, Uptown, City 12347"
            },
            {
                "first_name": "Carol",
                "last_name": "Miller",
                "email": "carol.miller@email.com",
                "phone": "+1-555-1003",
                "whatsapp_number": "+1-555-1003",
                "date_of_birth": date(1992, 11, 8),
                "gender": GenderEnum.FEMALE,
                "blood_group": BloodGroupEnum.B_POSITIVE,
                "address": "321 Elm Drive, Midtown, City 12348"
            }
        ]
        
        patients = []
        for patient_data in patients_data:
            patient = Patient(**patient_data)
            db.add(patient)
            patients.append(patient)
        
        db.commit()
        
        # Create appointments
        base_date = datetime.now() + timedelta(days=1)
        appointments_data = []
        
        for i in range(10):
            appointment_date = base_date + timedelta(days=random.randint(0, 30), hours=random.randint(9, 17))
            
            appointment = {
                "appointment_date": appointment_date,
                "duration_minutes": random.choice([30, 45, 60]),
                "status": random.choice(list(AppointmentStatusEnum)),
                "appointment_type": random.choice(list(AppointmentTypeEnum)),
                "reason": f"Medical consultation #{i+1}",
                "fee_amount": random.choice([150, 200, 250]),
                "patient_id": random.choice(patients).id,
                "doctor_id": random.choice(doctors).id,
                "clinic_id": clinic.id
            }
            appointments_data.append(appointment)
        
        for appointment_data in appointments_data:
            appointment = Appointment(**appointment_data)
            db.add(appointment)
        
        db.commit()
        
        print("✅ Sample data created successfully in MySQL!")
        print(f"📊 Created: 1 clinic, {len(doctors)} doctors, {len(patients)} patients, {len(appointments_data)} appointments")
        
        # Display MySQL connection info
        print(f"\n🗄️ MySQL Database Info:")
        print(f"Host: {os.getenv('MYSQL_HOST', 'localhost')}")
        print(f"Database: {os.getenv('MYSQL_DATABASE', 'hospital_appointment_system')}")
        print(f"User: {os.getenv('MYSQL_USER', 'root')}")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error creating sample data: {e}")
    finally:
        db.close()

def query_sample_data():
    """Query and display sample data from MySQL"""
    print("\n📊 Querying MySQL Database...")
    
    db = get_db_session()
    
    try:
        print("\n=== CLINICS ===")
        clinics = db.query(Clinic).all()
        for clinic in clinics:
            print(f"{clinic.name} - {clinic.phone}")
        
        print("\n=== DOCTORS ===")
        doctors = db.query(Doctor).all()
        for doctor in doctors:
            print(f"{doctor.full_name} - {doctor.specialty.value} - ${doctor.consultation_fee}")
        
        print("\n=== PATIENTS ===")
        patients = db.query(Patient).all()
        for patient in patients:
            print(f"{patient.full_name} - {patient.phone} - Age: {patient.age}")
        
        print("\n=== UPCOMING APPOINTMENTS ===")
        upcoming_appointments = db.query(Appointment).filter(
            Appointment.appointment_date > datetime.now(),
            Appointment.status.in_([AppointmentStatusEnum.SCHEDULED, AppointmentStatusEnum.CONFIRMED])
        ).order_by(Appointment.appointment_date).all()
        
        for appointment in upcoming_appointments:
            print(f"{appointment.appointment_date.strftime('%Y-%m-%d %H:%M')} - {appointment.patient.full_name} with {appointment.doctor.full_name}")
        
    except Exception as e:
        print(f"❌ Error querying data: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    create_sample_data()
    query_sample_data()