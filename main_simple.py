#!/usr/bin/env python3
"""
Simplified main.py without aiohttp dependencies
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from api.whatsapp_controller import router as whatsapp_router

app = FastAPI(
    title="Hospital WhatsApp Bot",
    description="WhatsApp appointment booking system",
    version="1.0.0"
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
    return {"message": "Hospital WhatsApp Bot API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "message": "Hospital system is running"}

@app.get("/status")
async def system_status():
    """Get system status"""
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
        
        db_service.close()
        
        return {
            "status": "healthy",
            "database": "connected",
            "clinics": clinic_count,
            "doctors": doctor_count,
            "patients": patient_count,
            "appointments": appointment_count
        }
    except Exception as e:
        return {
            "status": "error",
            "database": "disconnected",
            "error": str(e)
        }

if __name__ == "__main__":
    print("🏥 Starting Hospital Appointment System...")
    print("📍 Server will be available at: http://localhost:8000")
    print("📚 API Documentation: http://localhost:8000/docs")
    print("🔍 Health Check: http://localhost:8000/health")
    print("📊 System Status: http://localhost:8000/status")
    print("🛑 Press Ctrl+C to stop\n")
    
    uvicorn.run("main_simple:app", host="0.0.0.0", port=8000, reload=True)