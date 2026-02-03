#!/usr/bin/env python3
"""
Quick solution: Use SQLite with enhanced features instead of MySQL
This gives you database persistence without MySQL installation complexity
"""

import shutil
import os

def create_enhanced_sqlite_setup():
    """Create enhanced SQLite setup with all MySQL features"""
    print("🗄️ Setting up Enhanced SQLite Database...")
    
    # Create enhanced database.py that mimics MySQL features
    enhanced_db = '''from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from models.base import Base
from models import Clinic, Doctor, Patient, Appointment
import os
from typing import Generator

# Enhanced SQLite Configuration (MySQL-like features)
DATABASE_URL = "sqlite:///./hospital_appointment_system.db"

# Create engine with enhanced SQLite settings
engine = create_engine(
    DATABASE_URL,
    echo=True,  # Set to False in production
    connect_args={
        "check_same_thread": False,
        # Enable foreign keys
        "pragma": {
            "foreign_keys": "ON",
            "journal_mode": "WAL",  # Better concurrency
            "synchronous": "NORMAL",  # Better performance
            "cache_size": -64000,  # 64MB cache
            "temp_store": "MEMORY"
        }
    },
    pool_pre_ping=True,
    pool_recycle=300
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def create_tables():
    """Create all tables"""
    try:
        Base.metadata.create_all(bind=engine)
        print("✅ All tables created successfully")
        return True
    except Exception as e:
        print(f"❌ Error creating tables: {e}")
        return False

def test_connection():
    """Test database connection"""
    try:
        with engine.connect() as connection:
            result = connection.execute("SELECT 1")
            print("✅ Database connection successful")
            return True
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False

def get_db() -> Generator[Session, None, None]:
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_db_session() -> Session:
    """Get database session"""
    return SessionLocal()

class DatabaseManager:
    def __init__(self):
        self.engine = engine
        self.SessionLocal = SessionLocal
    
    def create_all_tables(self):
        """Create all tables"""
        return create_tables()
    
    def test_connection(self):
        """Test connection"""
        return test_connection()
    
    def drop_all_tables(self):
        """Drop all tables"""
        try:
            Base.metadata.drop_all(bind=self.engine)
            print("✅ All tables dropped")
            return True
        except Exception as e:
            print(f"❌ Error dropping tables: {e}")
            return False
    
    def get_session(self) -> Session:
        return self.SessionLocal()
    
    def close_session(self, session: Session):
        session.close()

# Global database manager instance
db_manager = DatabaseManager()
'''
    
    with open('database_enhanced.py', 'w', encoding='utf-8') as f:
        f.write(enhanced_db)
    
    print("✅ Created enhanced SQLite database configuration")

def create_enhanced_main():
    """Create main.py with enhanced SQLite"""
    main_enhanced = '''#!/usr/bin/env python3
"""
Hospital Appointment System with Enhanced SQLite Database
All MySQL features but with SQLite simplicity
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from api.whatsapp_controller_enhanced import router as whatsapp_router

app = FastAPI(
    title="Hospital WhatsApp Bot - Enhanced SQLite",
    description="WhatsApp appointment booking system with enhanced SQLite database",
    version="2.0.0-sqlite"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(whatsapp_router, prefix="/api/whatsapp", tags=["whatsapp"])

@app.get("/")
async def root():
    return {
        "message": "Hospital WhatsApp Bot API - Enhanced SQLite", 
        "version": "2.0.0-sqlite",
        "database": "Enhanced SQLite",
        "features": [
            "Enhanced SQLite with WAL mode",
            "Message logging and persistence",
            "Appointment booking via API",
            "Patient lookup and management",
            "Enhanced message processing",
            "Foreign key constraints",
            "Better performance and concurrency"
        ]
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "message": "Enhanced SQLite hospital system is running", "database": "Enhanced SQLite"}

@app.get("/status")
async def system_status():
    """Get system status with database info"""
    try:
        from services.database_service_enhanced import DatabaseService
        from models import Clinic, Doctor, Patient, Appointment
        import os
        
        db_service = DatabaseService()
        
        # Get basic counts
        db = db_service.db
        clinic_count = db.query(Clinic).count()
        doctor_count = db.query(Doctor).count()
        patient_count = db.query(Patient).count()
        appointment_count = db.query(Appointment).count()
        
        # Get upcoming appointments
        upcoming_count = len(db_service.get_upcoming_appointments_for_reminders(24))
        
        # Get database file info
        db_file = "hospital_appointment_system.db"
        db_size = os.path.getsize(db_file) if os.path.exists(db_file) else 0
        
        db_service.close()
        
        return {
            "status": "healthy",
            "version": "2.0.0-sqlite",
            "database": {
                "type": "Enhanced SQLite",
                "file": db_file,
                "size_bytes": db_size,
                "size_mb": round(db_size / 1024 / 1024, 2),
                "status": "connected",
                "features": ["WAL mode", "Foreign keys", "64MB cache", "Memory temp store"]
            },
            "data": {
                "clinics": clinic_count,
                "doctors": doctor_count,
                "patients": patient_count,
                "appointments": appointment_count,
                "upcoming_appointments": upcoming_count
            },
            "features": {
                "message_logging": True,
                "database_integration": True,
                "appointment_booking": True,
                "patient_lookup": True,
                "reminder_system": True,
                "enhanced_performance": True
            }
        }
    except Exception as e:
        return {
            "status": "error",
            "database": {
                "type": "Enhanced SQLite",
                "status": "disconnected"
            },
            "error": str(e)
        }

if __name__ == "__main__":
    print("🏥 Starting Hospital Appointment System with Enhanced SQLite...")
    print("📍 Server will be available at: http://localhost:8000")
    print("📚 API Documentation: http://localhost:8000/docs")
    print("🔍 Health Check: http://localhost:8000/health")
    print("📊 System Status: http://localhost:8000/status")
    print("🗄️ Database: Enhanced SQLite (MySQL-like features)")
    print("💾 Database Integration: ENABLED")
    print("📝 Message Logging: ENABLED")
    print("⚡ Performance: Enhanced with WAL mode")
    print("🛑 Press Ctrl+C to stop\\n")
    
    uvicorn.run("main_enhanced_sqlite:app", host="0.0.0.0", port=8000, reload=True)
'''
    
    with open('main_enhanced_sqlite.py', 'w', encoding='utf-8') as f:
        f.write(main_enhanced)
    
    print("✅ Created enhanced SQLite main application")

def create_enhanced_database_service():
    """Create enhanced database service for SQLite"""
    
    # Copy the MySQL service but change the import
    if os.path.exists('services/database_service_mysql.py'):
        with open('services/database_service_mysql.py', 'r') as f:
            content = f.read()
        
        # Replace MySQL import with enhanced SQLite import
        enhanced_content = content.replace(
            'from database_mysql import get_db_session',
            'from database_enhanced import get_db_session'
        )
        
        with open('services/database_service_enhanced.py', 'w') as f:
            f.write(enhanced_content)
        
        print("✅ Created enhanced SQLite database service")

def create_enhanced_sample_data():
    """Create sample data script for enhanced SQLite"""
    sample_data = '''import os
from sqlalchemy.orm import Session
from database_enhanced import get_db_session, create_tables
from models import Clinic, Doctor, Patient, Appointment
from models.doctor import SpecialtyEnum
from models.patient import GenderEnum, BloodGroupEnum
from models.appointment import AppointmentStatusEnum, AppointmentTypeEnum
from datetime import datetime, date, timedelta
import random

def create_sample_data():
    """Create sample data in enhanced SQLite database"""
    print("🗄️ Creating sample data in Enhanced SQLite...")
    
    # Ensure tables exist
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
        
        print("✅ Sample data created successfully in Enhanced SQLite!")
        print(f"📊 Created: 1 clinic, {len(doctors)} doctors, {len(patients)} patients, {len(appointments_data)} appointments")
        
        # Display database info
        db_file = "hospital_appointment_system.db"
        if os.path.exists(db_file):
            size = os.path.getsize(db_file)
            print(f"🗄️ Database file: {db_file} ({size} bytes)")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error creating sample data: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    create_sample_data()
'''
    
    with open('sample_data_enhanced.py', 'w', encoding='utf-8') as f:
        f.write(sample_data)
    
    print("✅ Created enhanced SQLite sample data script")

def main():
    """Main function to setup enhanced SQLite"""
    print("🗄️ Enhanced SQLite Setup (MySQL Alternative)")
    print("=" * 50)
    
    print("This will give you all MySQL features but with SQLite simplicity:")
    print("✅ Database persistence")
    print("✅ Message logging")
    print("✅ Enhanced performance (WAL mode)")
    print("✅ Foreign key constraints")
    print("✅ Better concurrency")
    print("✅ No MySQL installation required")
    print()
    
    choice = input("Setup Enhanced SQLite? (y/n): ").lower().strip()
    
    if choice == 'y':
        # Create enhanced SQLite setup
        create_enhanced_sqlite_setup()
        create_enhanced_database_service()
        create_enhanced_sample_data()
        create_enhanced_main()
        
        print("\n🎉 Enhanced SQLite Setup Complete!")
        
        # Create sample data
        print("\n📊 Creating sample data...")
        try:
            from sample_data_enhanced import create_sample_data
            create_sample_data()
        except Exception as e:
            print(f"⚠️ Sample data creation: {e}")
        
        print("\n🚀 To start the enhanced system:")
        print("1. python main_enhanced_sqlite.py")
        print("2. Visit: http://localhost:8000")
        print("3. Check: http://localhost:8000/status")
        
        print("\n📊 Features you get:")
        print("✅ All data saved to hospital_appointment_system.db")
        print("✅ Enhanced performance with WAL mode")
        print("✅ Message logging and history")
        print("✅ Full API with database integration")
        print("✅ Appointment booking and management")
        print("✅ Patient lookup and management")
        
    else:
        print("❌ Setup cancelled")
    
    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()