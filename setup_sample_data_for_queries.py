#!/usr/bin/env python3
"""
Setup sample data for testing database queries
"""

from database_mysql import db_manager
from models import Clinic, Doctor, Patient, Appointment
from models.doctor import SpecialtyEnum
from models.appointment import AppointmentStatusEnum
from datetime import datetime, timedelta
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def setup_sample_data():
    """Create sample data for testing database queries"""
    print("🏥 Setting up sample data for database queries...")
    
    try:
        # Test database connection
        if not db_manager.test_connection():
            print("❌ Database connection failed")
            return False
        
        # Create database and tables
        db_manager.create_database()
        db_manager.create_all_tables()
        
        session = db_manager.get_session()
        
        # Create sample clinics
        clinics_data = [
            {"name": "Cardiology Department", "address": "2nd Floor, Block A", "phone": "555-0101"},
            {"name": "Orthopedic Department", "address": "3rd Floor, Block B", "phone": "555-0102"},
            {"name": "Pediatric Department", "address": "1st Floor, Block C", "phone": "555-0103"},
            {"name": "Dermatology Department", "address": "4th Floor, Block A", "phone": "555-0104"},
            {"name": "General Medicine", "address": "Ground Floor, Block D", "phone": "555-0105"}
        ]
        
        clinics = []
        for clinic_data in clinics_data:
            existing_clinic = session.query(Clinic).filter(Clinic.name == clinic_data["name"]).first()
            if not existing_clinic:
                clinic = Clinic(**clinic_data)
                session.add(clinic)
                clinics.append(clinic)
            else:
                clinics.append(existing_clinic)
        
        session.commit()
        print(f"✅ Created {len(clinics)} clinics")
        
        # Create sample doctors
        doctors_data = [
            {"first_name": "Rajesh", "last_name": "Sharma", "email": "dr.sharma@hospital.com", "phone": "555-1001", 
             "license_number": "MED001", "specialty": SpecialtyEnum.CARDIOLOGY, "years_experience": 15, 
             "consultation_fee": 1000, "clinic_id": clinics[0].id},
            {"first_name": "Priya", "last_name": "Patel", "email": "dr.patel@hospital.com", "phone": "555-1002", 
             "license_number": "MED002", "specialty": SpecialtyEnum.ORTHOPEDICS, "years_experience": 12, 
             "consultation_fee": 800, "clinic_id": clinics[1].id},
            {"first_name": "Amit", "last_name": "Gupta", "email": "dr.gupta@hospital.com", "phone": "555-1003", 
             "license_number": "MED003", "specialty": SpecialtyEnum.PEDIATRICS, "years_experience": 10, 
             "consultation_fee": 600, "clinic_id": clinics[2].id},
            {"first_name": "Sunita", "last_name": "Singh", "email": "dr.singh@hospital.com", "phone": "555-1004", 
             "license_number": "MED004", "specialty": SpecialtyEnum.DERMATOLOGY, "years_experience": 8, 
             "consultation_fee": 700, "clinic_id": clinics[3].id},
            {"first_name": "Vikram", "last_name": "Kumar", "email": "dr.kumar@hospital.com", "phone": "555-1005", 
             "license_number": "MED005", "specialty": SpecialtyEnum.GENERAL_MEDICINE, "years_experience": 20, 
             "consultation_fee": 500, "clinic_id": clinics[4].id},
            {"first_name": "Neha", "last_name": "Agarwal", "email": "dr.agarwal@hospital.com", "phone": "555-1006", 
             "license_number": "MED006", "specialty": SpecialtyEnum.CARDIOLOGY, "years_experience": 7, 
             "consultation_fee": 900, "clinic_id": clinics[0].id},
            {"first_name": "Ravi", "last_name": "Joshi", "email": "dr.joshi@hospital.com", "phone": "555-1007", 
             "license_number": "MED007", "specialty": SpecialtyEnum.NEUROLOGY, "years_experience": 14, 
             "consultation_fee": 1200, "clinic_id": clinics[0].id}
        ]
        
        doctors = []
        for doctor_data in doctors_data:
            existing_doctor = session.query(Doctor).filter(Doctor.email == doctor_data["email"]).first()
            if not existing_doctor:
                doctor = Doctor(**doctor_data)
                session.add(doctor)
                doctors.append(doctor)
            else:
                doctors.append(existing_doctor)
        
        session.commit()
        print(f"✅ Created {len(doctors)} doctors")
        
        # Create sample patients
        patients_data = [
            {"first_name": "Rahul", "last_name": "Verma", "email": "rahul@email.com", "phone": "9876543210", "whatsapp_number": "9876543210"},
            {"first_name": "Anjali", "last_name": "Mehta", "email": "anjali@email.com", "phone": "9876543211", "whatsapp_number": "9876543211"},
            {"first_name": "Suresh", "last_name": "Yadav", "email": "suresh@email.com", "phone": "9876543212", "whatsapp_number": "9876543212"},
            {"first_name": "Kavita", "last_name": "Jain", "email": "kavita@email.com", "phone": "9876543213", "whatsapp_number": "9876543213"},
            {"first_name": "Manoj", "last_name": "Tiwari", "email": "manoj@email.com", "phone": "9876543214", "whatsapp_number": "9876543214"}
        ]
        
        patients = []
        for patient_data in patients_data:
            existing_patient = session.query(Patient).filter(Patient.email == patient_data["email"]).first()
            if not existing_patient:
                patient = Patient(**patient_data)
                session.add(patient)
                patients.append(patient)
            else:
                patients.append(existing_patient)
        
        session.commit()
        print(f"✅ Created {len(patients)} patients")
        
        # Create sample appointments
        appointments_data = []
        base_date = datetime.now() + timedelta(days=1)
        
        for i, patient in enumerate(patients):
            for j in range(2):  # 2 appointments per patient
                appointment_date = base_date + timedelta(days=i*2 + j)
                doctor = doctors[j % len(doctors)]
                
                appointments_data.append({
                    "patient_id": patient.id,
                    "doctor_id": doctor.id,
                    "clinic_id": doctor.clinic_id,
                    "appointment_date": appointment_date,
                    "appointment_time": appointment_date.time(),
                    "status": AppointmentStatusEnum.SCHEDULED,
                    "symptoms": f"Consultation for {doctor.specialty.value.replace('_', ' ')}",
                    "notes": "Sample appointment for testing"
                })
        
        appointments = []
        for apt_data in appointments_data:
            appointment = Appointment(**apt_data)
            session.add(appointment)
            appointments.append(appointment)
        
        session.commit()
        print(f"✅ Created {len(appointments)} appointments")
        
        session.close()
        
        print("\n🎉 Sample data setup completed successfully!")
        print("\n📊 Summary:")
        print(f"   - {len(clinics)} Clinics/Departments")
        print(f"   - {len(doctors)} Doctors")
        print(f"   - {len(patients)} Patients")
        print(f"   - {len(appointments)} Appointments")
        
        print("\n💡 Now you can test queries like:")
        print("   - 'show all doctors'")
        print("   - 'cardiology doctors'")
        print("   - 'my appointments' (with patient phone)")
        print("   - 'list clinics'")
        
        return True
        
    except Exception as e:
        print(f"❌ Error setting up sample data: {e}")
        logger.error(f"Sample data setup error: {e}")
        return False

if __name__ == "__main__":
    print("🏥 Hospital Database - Sample Data Setup")
    print("=" * 50)
    
    success = setup_sample_data()
    
    if success:
        print("\n✅ Setup completed! You can now test database queries.")
        print("\n🚀 Next steps:")
        print("1. Run: python test_database_queries.py")
        print("2. Run: python main.py")
        print("3. Run: python run_reminder_scheduler.py")
        print("4. Test WhatsApp queries like 'show all doctors'")
    else:
        print("\n❌ Setup failed. Please check database configuration.")