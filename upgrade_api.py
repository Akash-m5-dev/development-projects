#!/usr/bin/env python3
"""
Upgrade API to use enhanced WhatsApp controller with database integration
"""

import shutil
import os

def backup_current_controller():
    """Backup current controller"""
    print("📦 Backing up current WhatsApp controller...")
    
    current_file = "api/whatsapp_controller.py"
    backup_file = "api/whatsapp_controller_backup.py"
    
    if os.path.exists(current_file):
        shutil.copy2(current_file, backup_file)
        print(f"✅ Backed up to: {backup_file}")
    else:
        print("⚠️ Current controller not found")

def upgrade_controller():
    """Replace current controller with enhanced version"""
    print("🔄 Upgrading WhatsApp controller...")
    
    enhanced_file = "api/whatsapp_controller_enhanced.py"
    current_file = "api/whatsapp_controller.py"
    
    if os.path.exists(enhanced_file):
        shutil.copy2(enhanced_file, current_file)
        print(f"✅ Upgraded controller with database integration")
    else:
        print("❌ Enhanced controller not found")

def create_main_with_enhanced_api():
    """Create main file that uses enhanced API"""
    main_enhanced = '''#!/usr/bin/env python3
"""
Enhanced main.py with database-integrated WhatsApp controller
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from api.whatsapp_controller import router as whatsapp_router

app = FastAPI(
    title="Hospital WhatsApp Bot - Enhanced",
    description="WhatsApp appointment booking system with database integration",
    version="2.0.0"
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
        "message": "Hospital WhatsApp Bot API - Enhanced", 
        "version": "2.0.0",
        "features": [
            "Database integration",
            "Message logging",
            "Appointment booking via API",
            "Patient lookup",
            "Enhanced message processing"
        ]
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "message": "Enhanced hospital system is running"}

@app.get("/status")
async def system_status():
    """Get enhanced system status"""
    try:
        from services.database_service import DatabaseService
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
            "version": "2.0.0",
            "database": "connected",
            "clinics": clinic_count,
            "doctors": doctor_count,
            "patients": patient_count,
            "appointments": appointment_count,
            "upcoming_appointments": upcoming_count,
            "features": {
                "message_logging": True,
                "database_integration": True,
                "appointment_booking": True,
                "patient_lookup": True,
                "reminder_system": True
            }
        }
    except Exception as e:
        return {
            "status": "error",
            "database": "disconnected",
            "error": str(e)
        }

if __name__ == "__main__":
    print("🏥 Starting Enhanced Hospital Appointment System...")
    print("📍 Server will be available at: http://localhost:8000")
    print("📚 API Documentation: http://localhost:8000/docs")
    print("🔍 Health Check: http://localhost:8000/health")
    print("📊 System Status: http://localhost:8000/status")
    print("💾 Database Integration: ENABLED")
    print("📝 Message Logging: ENABLED")
    print("🛑 Press Ctrl+C to stop\\n")
    
    uvicorn.run("main_enhanced:app", host="0.0.0.0", port=8000, reload=True)
'''
    
    with open('main_enhanced.py', 'w', encoding='utf-8') as f:
        f.write(main_enhanced)
    
    print("✅ Created main_enhanced.py with database integration")

def main():
    """Main upgrade function"""
    print("🚀 Hospital API Enhancement")
    print("=" * 40)
    
    # Backup current controller
    backup_current_controller()
    
    # Upgrade controller
    upgrade_controller()
    
    # Create enhanced main
    create_main_with_enhanced_api()
    
    print("\n🎉 API Enhancement Complete!")
    print("\n📋 What's New:")
    print("✅ Database integration for messages")
    print("✅ Message logging and history")
    print("✅ Appointment booking via API")
    print("✅ Patient lookup by phone")
    print("✅ Enhanced message processing")
    print("✅ Better error handling")
    
    print("\n🏃‍♂️ To use enhanced API:")
    print("1. python main_enhanced.py")
    print("2. Visit: http://localhost:8000/docs")
    print("3. Test new endpoints in Postman")
    
    print("\n📱 New API Endpoints:")
    print("• POST /api/whatsapp/book-appointment")
    print("• GET /api/whatsapp/patient-appointments/{phone}")
    print("• GET /api/whatsapp/message-logs")
    
    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()