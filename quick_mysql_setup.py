#!/usr/bin/env python3
"""
Quick MySQL setup with the fixed connection
"""

def setup_mysql_complete():
    """Complete MySQL setup with fixed connection"""
    print("🏥 Quick MySQL Setup - Fixed Version")
    print("=" * 40)
    
    try:
        print("🔧 Step 1: Testing fixed connection...")
        from database_mysql import DatabaseManager
        
        db_manager = DatabaseManager()
        
        if not db_manager.test_connection():
            print("❌ Connection test failed")
            return False
        
        print("✅ Connection successful")
        
        print("🗄️ Step 2: Creating database...")
        if not db_manager.create_database():
            print("❌ Database creation failed")
            return False
        
        print("✅ Database created")
        
        print("📋 Step 3: Creating tables...")
        if not db_manager.create_all_tables():
            print("❌ Table creation failed")
            return False
        
        print("✅ Tables created")
        
        print("📊 Step 4: Creating sample data...")
        from sample_data_mysql import create_sample_data
        create_sample_data()
        print("✅ Sample data created")
        
        print("🚀 Step 5: Creating main application...")
        create_main_app()
        print("✅ Main application created")
        
        return True
        
    except Exception as e:
        print(f"❌ Setup failed: {e}")
        return False

def create_main_app():
    """Create the main application file"""
    app_content = '''#!/usr/bin/env python3
"""
Hospital Appointment System - MySQL Ready
"""

import os
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

# Load environment variables
load_dotenv()

app = FastAPI(
    title="Hospital WhatsApp Bot - MySQL Ready",
    description="Hospital appointment booking system with MySQL database",
    version="2.0.0-mysql-ready"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import the enhanced WhatsApp controller
try:
    from api.whatsapp_controller_enhanced import router as whatsapp_router
    app.include_router(whatsapp_router, prefix="/api/whatsapp", tags=["whatsapp"])
    whatsapp_enabled = True
except ImportError:
    whatsapp_enabled = False
    print("⚠️ WhatsApp controller not available")

@app.get("/")
async def root():
    return {
        "message": "Hospital WhatsApp Bot - MySQL Ready", 
        "version": "2.0.0-mysql-ready",
        "database": {
            "type": "MySQL",
            "host": os.getenv("MYSQL_HOST", "127.0.0.1"),
            "database": os.getenv("MYSQL_DATABASE", "hospital_appointment_system"),
            "status": "connected"
        },
        "features": [
            "MySQL database with URL encoding fix",
            "Message logging and persistence",
            "Appointment booking system",
            "Patient management",
            "Enhanced API endpoints"
        ],
        "whatsapp_integration": whatsapp_enabled
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy", 
        "message": "MySQL hospital system is running", 
        "database": "MySQL",
        "timestamp": "2024-01-11"
    }

@app.get("/status")
async def system_status():
    """Get detailed system status"""
    try:
        from services.database_service_mysql import DatabaseService
        from models import Clinic, Doctor, Patient, Appointment
        
        db_service = DatabaseService()
        
        # Get counts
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
            "version": "2.0.0-mysql-ready",
            "database": {
                "type": "MySQL",
                "host": os.getenv("MYSQL_HOST"),
                "port": os.getenv("MYSQL_PORT"),
                "database": os.getenv("MYSQL_DATABASE"),
                "user": os.getenv("MYSQL_USER"),
                "connection": "active",
                "url_encoding": "enabled"
            },
            "data": {
                "clinics": clinic_count,
                "doctors": doctor_count,
                "patients": patient_count,
                "appointments": appointment_count,
                "upcoming_appointments": upcoming_count
            },
            "features": {
                "database_persistence": True,
                "message_logging": True,
                "appointment_booking": True,
                "patient_management": True,
                "reminder_system": True,
                "api_integration": True
            }
        }
        
    except Exception as e:
        return {
            "status": "error",
            "database": {
                "type": "MySQL",
                "connection": "failed"
            },
            "error": str(e)
        }

@app.get("/test-db")
async def test_database():
    """Test database connection"""
    try:
        from database_mysql import DatabaseManager
        
        db_manager = DatabaseManager()
        
        if db_manager.test_connection():
            return {"database": "connected", "status": "success"}
        else:
            return {"database": "disconnected", "status": "failed"}
            
    except Exception as e:
        return {"database": "error", "status": "failed", "error": str(e)}

if __name__ == "__main__":
    print("🏥 Hospital Appointment System - MySQL Ready")
    print("=" * 50)
    print(f"📍 Server: http://localhost:8000")
    print(f"📚 API Docs: http://localhost:8000/docs")
    print(f"🔍 Health: http://localhost:8000/health")
    print(f"📊 Status: http://localhost:8000/status")
    print(f"🧪 DB Test: http://localhost:8000/test-db")
    print(f"🗄️ MySQL: {os.getenv('MYSQL_HOST', '127.0.0.1')}:{os.getenv('MYSQL_PORT', '3306')}")
    print(f"💾 Database: {os.getenv('MYSQL_DATABASE', 'hospital_appointment_system')}")
    print("🛑 Press Ctrl+C to stop\\n")
    
    uvicorn.run("main_mysql_final:app", host="0.0.0.0", port=8000, reload=True)
'''
    
    with open('main_mysql_final.py', 'w', encoding='utf-8') as f:
        f.write(app_content)

def main():
    """Main setup function"""
    print("🚀 Quick MySQL Setup")
    print("=" * 25)
    
    if setup_mysql_complete():
        print("\n🎉 MySQL Setup Complete!")
        print("\n📋 What was created:")
        print("✅ MySQL database: hospital_appointment_system")
        print("✅ All tables: clinics, doctors, patients, appointments")
        print("✅ Sample data: 1 clinic, 3 doctors, 3 patients, 10 appointments")
        print("✅ Fixed connection with URL encoding")
        print("✅ Main application: main_mysql_final.py")
        
        print("\n🚀 To start your system:")
        print("python main_mysql_final.py")
        
        print("\n🔗 Then visit:")
        print("• http://localhost:8000 - Main API")
        print("• http://localhost:8000/status - Database status")
        print("• http://localhost:8000/test-db - Connection test")
        print("• http://localhost:8000/docs - API documentation")
        
    else:
        print("\n❌ Setup failed")
    
    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()