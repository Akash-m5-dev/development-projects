#!/usr/bin/env python3
"""
Direct MySQL setup with your credentials
"""

import os
from dotenv import load_dotenv

def setup_mysql_with_your_credentials():
    """Setup MySQL database with your specific credentials"""
    print("🏥 Setting up MySQL with Your Credentials")
    print("=" * 45)
    
    # Load environment variables
    load_dotenv()
    
    try:
        print("🔍 Testing connection...")
        from database_mysql import DatabaseManager
        
        db_manager = DatabaseManager()
        
        # Test connection
        if not db_manager.test_connection():
            print("❌ Connection failed")
            return False
        
        print("✅ MySQL connection successful")
        
        # Create database
        print("🗄️ Creating database...")
        if db_manager.create_database():
            print("✅ Database created")
        else:
            print("❌ Database creation failed")
            return False
        
        # Create tables
        print("📋 Creating tables...")
        if db_manager.create_all_tables():
            print("✅ Tables created")
        else:
            print("❌ Table creation failed")
            return False
        
        # Create sample data
        print("📊 Creating sample data...")
        from sample_data_mysql import create_sample_data
        create_sample_data()
        
        print("\n🎉 MySQL setup completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Setup failed: {e}")
        return False

def create_mysql_main_app():
    """Create the main MySQL application"""
    main_content = '''#!/usr/bin/env python3
"""
Hospital Appointment System with MySQL - Your Configuration
"""

import os
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from api.whatsapp_controller_enhanced import router as whatsapp_router

# Load environment variables
load_dotenv()

app = FastAPI(
    title="Hospital WhatsApp Bot - MySQL",
    description="WhatsApp appointment booking system with MySQL database",
    version="2.0.0-mysql"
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
        "message": "Hospital WhatsApp Bot API - MySQL", 
        "version": "2.0.0-mysql",
        "database": "MySQL",
        "host": os.getenv("MYSQL_HOST"),
        "features": [
            "MySQL database integration",
            "Message logging and persistence",
            "Appointment booking via API",
            "Patient lookup and management",
            "Enhanced message processing",
            "Reminder system"
        ]
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy", 
        "message": "MySQL hospital system is running", 
        "database": "MySQL",
        "host": os.getenv("MYSQL_HOST")
    }

@app.get("/status")
async def system_status():
    """Get system status with MySQL info"""
    try:
        from services.database_service_mysql import DatabaseService
        from models import Clinic, Doctor, Patient, Appointment
        
        db_service = DatabaseService()
        
        # Get basic counts
        db = db_service.db
        clinic_count = db.query(Clinic).count()
        doctor_count = db.query(Doctor).count()
        patient_count = db.query(Patient).count()
        appointment_count = db.query(Appointment).count()
        
        # Get upcoming appointments
        upcoming_count = len(db_service.get_upcoming_appointments_for_reminders(24))
        
        db_service.close()
        
        return {
            "status": "healthy",
            "version": "2.0.0-mysql",
            "database": {
                "type": "MySQL",
                "host": os.getenv("MYSQL_HOST"),
                "port": os.getenv("MYSQL_PORT"),
                "database": os.getenv("MYSQL_DATABASE"),
                "user": os.getenv("MYSQL_USER"),
                "status": "connected"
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
                "data_persistence": True
            }
        }
    except Exception as e:
        return {
            "status": "error",
            "database": {
                "type": "MySQL",
                "host": os.getenv("MYSQL_HOST"),
                "status": "disconnected"
            },
            "error": str(e)
        }

if __name__ == "__main__":
    print("🏥 Starting Hospital Appointment System with MySQL...")
    print(f"📍 Server: http://localhost:8000")
    print(f"📚 API Docs: http://localhost:8000/docs")
    print(f"🔍 Health: http://localhost:8000/health")
    print(f"📊 Status: http://localhost:8000/status")
    print(f"🗄️ Database: MySQL at {os.getenv('MYSQL_HOST', '127.0.0.1')}:{os.getenv('MYSQL_PORT', '3306')}")
    print(f"💾 Database Name: {os.getenv('MYSQL_DATABASE', 'hospital_appointment_system')}")
    print("🛑 Press Ctrl+C to stop\\n")
    
    uvicorn.run("main_mysql_ready:app", host="0.0.0.0", port=8000, reload=True)
'''
    
    with open('main_mysql_ready.py', 'w', encoding='utf-8') as f:
        f.write(main_content)
    
    print("✅ Created main_mysql_ready.py")

def main():
    """Main setup function"""
    print("🏥 MySQL Direct Setup")
    print("=" * 25)
    print("Using your credentials:")
    print("• Host: 127.0.0.1:3306")
    print("• User: root")
    print("• Password: Balu@2000")
    print("• Database: hospital_appointment_system")
    print()
    
    # Setup MySQL
    if setup_mysql_with_your_credentials():
        # Create main app
        create_mysql_main_app()
        
        print("\n🎉 MySQL Setup Complete!")
        print("\n🚀 To start your hospital system:")
        print("1. python main_mysql_ready.py")
        print("2. Visit: http://localhost:8000")
        print("3. Check: http://localhost:8000/status")
        
        print("\n📊 Your MySQL database now contains:")
        print("✅ Hospital appointment system database")
        print("✅ All tables (clinics, doctors, patients, appointments)")
        print("✅ Sample data for testing")
        print("✅ Enhanced API with database integration")
        
        print("\n🔗 API Endpoints:")
        print("• GET /status - Database status")
        print("• POST /api/whatsapp/send - Send messages")
        print("• POST /api/whatsapp/book-appointment - Book appointments")
        print("• GET /api/whatsapp/patient-appointments/{phone} - Get patient appointments")
        
    else:
        print("\n❌ Setup failed. Please check MySQL server and credentials.")
    
    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()